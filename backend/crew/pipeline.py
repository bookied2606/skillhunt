"""
CrewAI Pipeline Orchestration for Talent Scouting and Engagement.
"""

import json
import os
import re
from typing import Any

os.environ["OPENAI_API_KEY"] = "fake-key-not-needed"
_crewai_local_root = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".crewai_local")
os.makedirs(_crewai_local_root, exist_ok=True)
os.environ.setdefault("LOCALAPPDATA", _crewai_local_root)
os.environ.setdefault("APPDATA", _crewai_local_root)
os.environ.setdefault("CREWAI_STORAGE_DIR", "catalyst")

from crewai import Crew, Process
from crew.agents import talent_scout_agent, engagement_agent
from crew.tasks import create_scout_task, create_engagement_task
from utils.scoring import calculate_combined_score


def run_pipeline(jd_text: str) -> list[dict]:
    """
    Run the complete talent scouting and engagement pipeline.
    
    Workflow:
    1. Parse job description and find top 5 matching candidates (Talent Scout)
    2. Simulate conversations and score interest for each candidate (Engagement Agent)
    3. Format and return ranked results
    
    Args:
        jd_text: Raw job description text
    
    Returns:
        List of top 5 candidates with:
        - All candidate fields (id, name, role, company, location, skills, experience, salary)
        - match_score: 0-100 based on JD match
        - interest_score: 0-100 based on conversation 
        - combined_score: 50% match + 50% interest
        - match_reasons: Explanation of match score
        - interest_reason: Explanation of interest score
        - conversation: List of message exchanges
        
        Sorted by combined_score descending
    """
    # Stage 1: Scout candidates from JD.
    scout_task = create_scout_task(jd_text)
    scout_crew = Crew(
        agents=[talent_scout_agent],
        tasks=[scout_task],
        process=Process.sequential,
        verbose=True
    )
    scout_result = scout_crew.kickoff(inputs={"jd_text": jd_text})
    scout_candidates = _parse_candidates_output(scout_result, stage="scout")
    scout_candidates = scout_candidates[:5]
    if not scout_candidates:
        raise ValueError("Scout stage returned no candidates")

    # Stage 2: Pass the actual top-5 candidates into engagement task.
    engagement_task = create_engagement_task(scout_candidates)
    engagement_crew = Crew(
        agents=[engagement_agent],
        tasks=[engagement_task],
        process=Process.sequential,
        verbose=True
    )
    engagement_result = engagement_crew.kickoff(
        inputs={
            "jd_text": jd_text,
            "candidates": scout_candidates
        }
    )

    # Format and rank final output.
    return _format_pipeline_results(engagement_result, scout_candidates)


def _extract_kickoff_text(raw_results: Any) -> str:
    """Extract string output from Crew kickoff result."""
    if isinstance(raw_results, str):
        return raw_results

    raw_attr = getattr(raw_results, "raw", None)
    if isinstance(raw_attr, str):
        return raw_attr

    return str(raw_results)


def _strip_markdown_fences(raw_text: str) -> str:
    """Allow parsing when model wraps JSON in markdown code fences."""
    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```json\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"^```\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _parse_candidates_output(raw_results: Any, stage: str) -> list[dict]:
    """
    Parse CrewOutput payload into a candidate list.

    CrewAI kickoff returns a CrewOutput object; use `result.raw` if available,
    otherwise fall back to `str(result)`.
    """
    raw_text = _strip_markdown_fences(_extract_kickoff_text(raw_results))
    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Failed to parse {stage} output as JSON. Raw output: {raw_text}"
        ) from exc

    if isinstance(parsed, dict) and isinstance(parsed.get("candidates"), list):
        candidates = parsed["candidates"]
    elif isinstance(parsed, list):
        candidates = parsed
    else:
        raise ValueError(
            f"{stage.capitalize()} output JSON does not contain a candidates list. "
            f"Raw output: {raw_text}"
        )

    candidate_dicts = [item for item in candidates if isinstance(item, dict)]
    if not candidate_dicts:
        raise ValueError(f"{stage.capitalize()} output has no valid candidate objects")

    return candidate_dicts


def _safe_int_score(value: Any, default: int = 0) -> int:
    """Convert score values to int safely."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _format_pipeline_results(raw_results: Any, scout_candidates: list[dict]) -> list[dict]:
    """
    Format raw crew results into final candidate list.
    
    Args:
        raw_results: Raw output from crew.kickoff()
    
    Returns:
        Formatted list of candidates sorted by combined_score.
    """
    engagement_candidates = _parse_candidates_output(raw_results, stage="engagement")
    scout_by_id = {
        candidate.get("id"): candidate
        for candidate in scout_candidates
        if isinstance(candidate, dict)
    }

    processed_candidates = []
    for candidate in engagement_candidates:
        candidate_id = candidate.get("id")
        merged_candidate = {}

        if candidate_id in scout_by_id:
            merged_candidate.update(scout_by_id[candidate_id])
        merged_candidate.update(candidate)

        match_score = _safe_int_score(merged_candidate.get("match_score"), default=0)
        interest_score = _safe_int_score(merged_candidate.get("interest_score"), default=0)
        merged_candidate["match_score"] = match_score
        merged_candidate["interest_score"] = interest_score
        merged_candidate["combined_score"] = calculate_combined_score(match_score, interest_score)
        processed_candidates.append(merged_candidate)

    if not processed_candidates:
        raise ValueError("Engagement stage returned no candidates to rank")

    processed_candidates.sort(
        key=lambda x: x.get("combined_score", 0),
        reverse=True
    )
    return processed_candidates[:5]
