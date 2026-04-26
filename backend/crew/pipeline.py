"""
CrewAI Pipeline Orchestration for Talent Scouting and Engagement.
"""

from crewai import Crew, Process
from crew.agents import talent_scout_agent, engagement_agent
from crew.tasks import create_scout_task, create_engagement_task
from utils.scoring import calculate_combined_score


def run_pipeline(jd_text: str) -> list:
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
    try:
        # Create tasks
        scout_task = create_scout_task(jd_text)
        engagement_task = create_engagement_task([])  # Will be populated by scout task
        
        # Create Crew
        crew = Crew(
            agents=[talent_scout_agent, engagement_agent],
            tasks=[scout_task, engagement_task],
            process=Process.sequential,
            verbose=True
        )
        
        # Run the crew
        result = crew.kickoff(
            inputs={
                "jd_text": jd_text
            }
        )
        
        # Parse and format results
        formatted_results = _format_pipeline_results(result)
        
        return formatted_results
    
    except Exception as e:
        return {
            "error": f"Pipeline execution failed: {str(e)}"
        }


def _format_pipeline_results(raw_results) -> list:
    """
    Format raw crew results into final candidate list.
    
    Args:
        raw_results: Raw output from crew.kickoff()
    
    Returns:
        Formatted list of candidates sorted by combined_score
    """
    # This is a placeholder - actual formatting will depend on crew output structure
    # The crew output will contain candidate data from both agents
    
    # For now, return a structured response
    if isinstance(raw_results, dict) and 'error' in raw_results:
        return [raw_results]
    
    # Extract candidates from crew output
    candidates = []
    
    try:
        # The crew will pass candidate data between tasks
        # Engagement task will add conversation and interest_score
        # Scout task provides match_score
        
        if isinstance(raw_results, list):
            candidates = raw_results
        elif isinstance(raw_results, dict):
            # Try to extract candidates from dict structure
            if 'candidates' in raw_results:
                candidates = raw_results['candidates']
            else:
                # Raw results might be the candidates directly
                candidates = [raw_results]
        
        # Process each candidate to calculate combined_score
        processed_candidates = []
        for candidate in candidates:
            if isinstance(candidate, dict):
                match_score = candidate.get('match_score', 50)
                interest_score = candidate.get('interest_score', 50)
                
                combined_score = calculate_combined_score(match_score, interest_score)
                candidate['combined_score'] = combined_score
                
                processed_candidates.append(candidate)
        
        # Sort by combined_score descending
        processed_candidates.sort(
            key=lambda x: x.get('combined_score', 0),
            reverse=True
        )
        
        return processed_candidates
    
    except Exception as e:
        return {
            "error": f"Error formatting results: {str(e)}"
        }
