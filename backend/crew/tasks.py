"""
CrewAI Tasks for Talent Scouting and Engagement Pipeline.
"""

import json

from crewai import Task
from crew.agents import talent_scout_agent, engagement_agent


def create_scout_task(jd_text: str) -> Task:
    """
    Create a scout task to parse JD and find top 5 matching candidates.
    
    Args:
        jd_text: Raw job description text
    
    Returns:
        Task instance
    """
    return Task(
        description=f"Parse this job description and find top 5 matching candidates. Job Description: {jd_text}",
        expected_output="A list of top 5 candidates with their match scores and match reasons",
        agent=talent_scout_agent
    )


def create_engagement_task(candidates: list[dict]) -> Task:
    """
    Create an engagement task to simulate conversations and score interest.
    
    Args:
        candidates: Top candidates from the scout stage
    
    Returns:
        Task instance
    """
    candidates_payload = json.dumps(candidates, ensure_ascii=True)

    return Task(
        description=(
            "Given this exact top-5 candidate list, simulate a natural outreach "
            "conversation for each candidate and score their interest level. "
            "Return JSON only.\n"
            f"Candidates: {candidates_payload}"
        ),
        expected_output="All 5 candidates with their conversation transcripts and interest scores",
        agent=engagement_agent
    )
