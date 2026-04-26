"""
Candidate Matcher Tool to find best matches for a job description.
"""

import json
import os
from crewai.tools import tool
from utils.scoring import calculate_match_score


def load_candidates() -> list:
    """Load candidates from data/candidates.json"""
    candidates_path = os.path.join(
        os.path.dirname(__file__), '..', 'data', 'candidates.json'
    )
    try:
        with open(candidates_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading candidates: {e}")
        return []


def get_match_reasons(candidate: dict, jd: dict) -> str:
    """
    Generate human-readable explanation of why candidate scored that way.
    
    Args:
        candidate: Candidate dict
        jd: Parsed JD dict
    
    Returns:
        String explanation of match reasoning
    """
    reasons = []
    
    # Skills explanation
    candidate_skills = set(skill.lower() for skill in candidate.get('skills', []))
    required_skills = set(skill.lower() for skill in jd.get('required_skills', []))
    
    if required_skills:
        matching_skills = candidate_skills.intersection(required_skills)
        matched_count = len(matching_skills)
        required_count = len(required_skills)
        
        if matched_count > 0:
            matched_list = ', '.join([s.title() for s in sorted(matching_skills)])
            reasons.append(
                f"Matched {matched_count} out of {required_count} required skills ({matched_list})"
            )
        else:
            reasons.append(f"No skills matched (0 out of {required_count})")
    else:
        reasons.append("No specific skills required")
    
    # Experience explanation
    candidate_exp = candidate.get('experience_years', 0)
    required_exp = jd.get('experience_years', 0)
    
    if candidate_exp >= required_exp:
        reasons.append("Experience meets requirement")
    elif candidate_exp >= required_exp - 1:
        reasons.append(f"Experience slightly below requirement ({candidate_exp} vs {required_exp} years)")
    else:
        reasons.append(f"Experience below requirement ({candidate_exp} vs {required_exp} years)")
    
    # Location explanation
    candidate_location = candidate.get('location', '').lower()
    required_location = jd.get('location', '').lower()
    
    if candidate_location and required_location:
        if candidate_location == required_location:
            reasons.append("Location matches")
        else:
            reasons.append(f"Location mismatch ({candidate.get('location')} vs {jd.get('location')})")
    else:
        reasons.append("Location not specified")
    
    return ". ".join(reasons) + "."


@tool
def match_candidates(jd: dict) -> list:
    """
    Find and rank top 5 candidates matching the job description.
    
    Args:
        jd: Parsed job description dict with:
            - role: job title
            - skills: list of required skills
            - experience_years: required experience
            - location: required location
            - salary_lpa: salary range
    
    Returns:
        List of top 5 candidates with match_score and match_reasons:
        [
            {
                "id": 1,
                "name": "John Doe",
                "match_score": 85,
                "match_reasons": "...",
                ... other candidate fields
            }
        ]
    """
    try:
        # Load all candidates
        candidates = load_candidates()
        
        if not candidates:
            return {"error": "No candidates found in database"}
        
        # Ensure JD has required_skills field
        if 'skills' in jd and 'required_skills' not in jd:
            jd['required_skills'] = jd['skills']
        
        # Calculate match score for each candidate
        scored_candidates = []
        for candidate in candidates:
            match_score = calculate_match_score(candidate, jd)
            match_reasons = get_match_reasons(candidate, jd)
            
            # Create candidate dict with score and reasons
            candidate_with_score = candidate.copy()
            candidate_with_score['match_score'] = match_score
            candidate_with_score['match_reasons'] = match_reasons
            
            scored_candidates.append(candidate_with_score)
        
        # Sort by match_score descending
        scored_candidates.sort(key=lambda x: x['match_score'], reverse=True)
        
        # Return top 5
        top_5 = scored_candidates[:5]
        
        return top_5
    
    except Exception as e:
        return {"error": f"Error matching candidates: {str(e)}"}
