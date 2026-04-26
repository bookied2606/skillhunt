"""
CrewAI Tasks for Talent Scouting and Engagement Pipeline.
"""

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


def create_engagement_task(candidates: list) -> Task:
    """
    Create an engagement task to simulate conversations and score interest.
    
    Args:
        candidates: List of top 5 candidates from scout task
    
    Returns:
        Task instance
    """
    candidates_str = str(candidates)
    
    return Task(
        description=f"For each of the top 5 candidates provided, simulate a natural conversation and score their interest level. Candidates: {candidates_str}",
        expected_output="All 5 candidates with their conversation transcripts and interest scores",
        agent=engagement_agent
    )
