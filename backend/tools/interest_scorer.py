"""
Interest Scorer Tool to evaluate candidate interest from conversation.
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


def format_conversation(conversation: list) -> str:
    """
    Format conversation list into readable string for Gemini analysis.
    
    Args:
        conversation: List of message dicts
    
    Returns:
        Formatted conversation string
    """
    formatted = []
    for msg in conversation:
        sender = msg.get('sender', 'Unknown')
        message = msg.get('message', '')
        formatted.append(f"{sender}: {message}")
    
    return "\n".join(formatted)


@tool
def score_candidate_interest(conversation: list) -> dict:
    """
    Score candidate's level of interest based on conversation.
    
    Analyzes the conversation to determine interest level:
    - 75-100: Agreed to interview or call
    - 50-74: Interested but asked more questions
    - 25-49: Said they will think about it
    - 0-24: Declined the opportunity
    
    Args:
        conversation: List of message dicts with "sender" and "message" keys
                     [
                         {"sender": "Recruiter", "message": "..."},
                         {"sender": "Candidate Name", "message": "..."}
                     ]
    
    Returns:
        Dict with:
        {
            "interest_score": int (0-100),
            "interest_reason": str (one sentence explanation)
        }
    """
    try:
        if not conversation or isinstance(conversation, dict) and 'error' in conversation:
            return {
                "interest_score": 0,
                "interest_reason": "No valid conversation data available"
            }
        
        # Format conversation for Gemini
        formatted_conversation = format_conversation(conversation)
        
        prompt = f"""Read this conversation between a recruiter and candidate and return ONLY a raw JSON object. No markdown, no backticks, no explanation. Just the JSON.

Conversation:
{formatted_conversation}

Return:
{{
  "interest_score": 85,
  "interest_reason": "one sentence explaining the candidate's level of interest"
}}"""

        # Call Gemini API
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Strip markdown backticks if present
        response_text = re.sub(r'^```json\n?', '', response_text)
        response_text = re.sub(r'\n?```$', '', response_text)
        response_text = re.sub(r'^```\n?', '', response_text)
        response_text = response_text.strip()
        
        # Parse JSON
        result = json.loads(response_text)
        
        # Validate score is within 0-100 range
        if 'interest_score' in result:
            result['interest_score'] = max(0, min(100, int(result['interest_score'])))
        else:
            result['interest_score'] = 50
        
        # Ensure interest_reason exists
        if 'interest_reason' not in result:
            result['interest_reason'] = "Unable to determine candidate interest level"
        
        return result
    
    except json.JSONDecodeError as e:
        return {
            "interest_score": 50,
            "interest_reason": f"Unable to parse interest from conversation: {str(e)}"
        }
    except Exception as e:
        return {
            "interest_score": 50,
            "interest_reason": f"Error scoring candidate interest: {str(e)}"
        }
