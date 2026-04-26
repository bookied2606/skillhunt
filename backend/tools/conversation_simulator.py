"""
Conversation Simulator Tool to generate realistic recruiter-candidate chats.
"""

import json
import os
import re
import time
import google.generativeai as genai
from dotenv import load_dotenv
from crewai.tools import tool

load_dotenv()

# Configure Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"), transport="rest")
_model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-001")
if "/" in _model_name:
    _model_name = _model_name.split("/", 1)[1]
model = genai.GenerativeModel(_model_name)


@tool
def simulate_conversation(candidate: dict, jd: dict) -> list:
    """
    Simulate a realistic WhatsApp conversation between recruiter and candidate.
    
    Args:
        candidate: Candidate dict with name, current_role, current_company, 
                  skills, experience_years, personality
        jd: Parsed JD dict with role, skills, location, salary_lpa
    
    Returns:
        List of message dicts:
        [
            {"sender": "Recruiter", "message": "..."},
            {"sender": "candidate_name", "message": "..."}
        ]
    """
    try:
        # Extract candidate and JD info
        name = candidate.get('name', 'Candidate')
        current_role = candidate.get('current_role', 'Software Engineer')
        current_company = candidate.get('current_company', 'Tech Company')
        skills = ', '.join(candidate.get('skills', []))
        experience_years = candidate.get('experience_years', 5)
        personality = candidate.get('personality', 'professional')
        
        jd_role = jd.get('role', 'Software Engineer')
        jd_skills = ', '.join(jd.get('required_skills', jd.get('skills', [])))
        jd_location = jd.get('location', 'Bangalore')
        jd_salary = jd.get('salary_lpa', 'Competitive')
        
        prompt = f"""You are simulating a real WhatsApp conversation between a recruiter and a job candidate.

Recruiter is from a company reaching out to a candidate they found.

Candidate Profile:
- Name: {name}
- Current Role: {current_role}
- Current Company: {current_company}
- Skills: {skills}
- Experience: {experience_years} years
- Personality type: {personality}

Job Details:
- Role: {jd_role}
- Required Skills: {jd_skills}
- Location: {jd_location}
- Salary: {jd_salary}

STRICT RULES:
1. Recruiter opens with a warm friendly introduction, never reveals they are AI
2. Recruiter says they came across the candidate's profile and are impressed
3. Recruiter briefly explains the role and why candidate is a great fit
4. Candidate replies based on their personality type exactly
5. They exchange exactly 7-8 messages total going back and forth naturally
6. Messages are short, casual, warm — like real WhatsApp texts
7. Recruiter asks if candidate is open to a quick call or interview
8. Conversation ends with candidate either agreeing to interview or politely declining based on personality
9. Return ONLY a JSON array. No explanation, no markdown, no backticks.

Return format:
[
  {{"sender": "Recruiter", "message": "message text here"}},
  {{"sender": "{name}", "message": "message text here"}}
]"""

        # Sleep 1 second to avoid rate limiting
        time.sleep(1)
        
        # Call Gemini API
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Strip markdown backticks if present
        response_text = re.sub(r'^```json\n?', '', response_text)
        response_text = re.sub(r'\n?```$', '', response_text)
        response_text = re.sub(r'^```\n?', '', response_text)
        response_text = response_text.strip()
        
        # Parse JSON
        conversation = json.loads(response_text)
        
        return conversation
    
    except json.JSONDecodeError as e:
        return {
            "error": f"Failed to parse conversation JSON: {str(e)}"
        }
    except Exception as e:
        return {
            "error": f"Error simulating conversation: {str(e)}"
        }
