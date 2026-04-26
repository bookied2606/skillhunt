"""
Scoring utilities for candidate matching and evaluation.
"""


def calculate_match_score(candidate: dict, jd: dict) -> int:
    """
    Calculate match score for a candidate against a job description.
    
    Scoring breakdown:
    - Skills overlap: 50 points max (matching skills / required skills * 50)
    - Experience: 30 points max (based on experience_years comparison)
    - Location: 20 points max (exact match)
    
    Args:
        candidate: Candidate dict with 'skills', 'experience_years', 'location'
        jd: Parsed JD dict with 'required_skills', 'experience_years', 'location'
    
    Returns:
        Integer score 0-100
    """
    total_score = 0
    
    # Skills overlap: 50 points max
    candidate_skills = set(skill.lower() for skill in candidate.get('skills', []))
    required_skills = set(skill.lower() for skill in jd.get('required_skills', []))
    
    if required_skills:
        matching_skills = len(candidate_skills.intersection(required_skills))
        skills_score = round((matching_skills / len(required_skills)) * 50)
    else:
        skills_score = 50  # Full credit if JD has no required skills
    
    total_score += skills_score
    
    # Experience: 30 points max
    candidate_exp = candidate.get('experience_years', 0)
    required_exp = jd.get('experience_years', 0)
    
    if candidate_exp >= required_exp:
        experience_score = 30
    elif candidate_exp >= required_exp - 1:
        experience_score = 15
    else:
        experience_score = 0
    
    total_score += experience_score
    
    # Location: 20 points max
    candidate_location = candidate.get('location', '').lower()
    required_location = jd.get('location', '').lower()
    
    if candidate_location and required_location and candidate_location == required_location:
        location_score = 20
    else:
        location_score = 0
    
    total_score += location_score
    
    return int(total_score)


def calculate_combined_score(match_score: int, interest_score: int) -> int:
    """
    Calculate combined score from match score and interest score.
    
    Formula: (match_score * 0.5) + (interest_score * 0.5)
    
    Args:
        match_score: Match score (0-100)
        interest_score: Interest score (0-100)
    
    Returns:
        Combined integer score (0-100)
    """
    combined = (match_score * 0.5) + (interest_score * 0.5)
    return round(combined)
