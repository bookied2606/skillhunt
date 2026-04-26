"""
Job Description Parser Tool using Gemini API.
"""

import json
import os
import re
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
def parse_job_description(jd_text: str) -> dict:
    """
    Parse a raw job description using Gemini and extract structured information.
    
    Args:
        jd_text: Raw job description text
    
    Returns:
        Dictionary with extracted JD information:
        {
            "role": "job title",
            "skills": ["skill1", "skill2"],
            "experience_years": number,
            "location": "city name",
            "salary_lpa": "salary range or Not mentioned"
        }
    """
    try:
        prompt = f"""Extract information from this job description and return ONLY a raw JSON object. No markdown, no backticks, no explanation. Just the JSON.

Return this exact structure:
{{
  "role": "job title here",
  "skills": ["skill1", "skill2"],
  "experience_years": 3,
  "location": "city name",
  "salary_lpa": "10-15 LPA or Not mentioned"
}}

Job Description:
{jd_text}"""

        # Call Gemini API
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Strip markdown backticks if present
        response_text = re.sub(r'^```json\n?', '', response_text)
        response_text = re.sub(r'\n?```$', '', response_text)
        response_text = re.sub(r'^```\n?', '', response_text)
        response_text = response_text.strip()
        
        # Parse JSON
        parsed_jd = json.loads(response_text)
        
        # Ensure required fields are present
        required_fields = ["role", "skills", "experience_years", "location", "salary_lpa"]
        for field in required_fields:
            if field not in parsed_jd:
                parsed_jd[field] = None
        
        return parsed_jd
    
    except json.JSONDecodeError as e:
        return {
            "error": f"Failed to parse JSON from Gemini response: {str(e)}",
            "role": None,
            "skills": [],
            "experience_years": 0,
            "location": None,
            "salary_lpa": None
        }
    except Exception as e:
        return {
            "error": f"Error parsing job description: {str(e)}",
            "role": None,
            "skills": [],
            "experience_years": 0,
            "location": None,
            "salary_lpa": None
        }
