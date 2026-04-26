"""
FastAPI Backend for AI-Powered Talent Scouting & Engagement Agent.
"""

import os

os.environ["OPENAI_API_KEY"] = "fake-key-not-needed"
_crewai_local_root = os.path.join(os.path.dirname(__file__), ".crewai_local")
os.makedirs(_crewai_local_root, exist_ok=True)
os.environ.setdefault("LOCALAPPDATA", _crewai_local_root)
os.environ.setdefault("APPDATA", _crewai_local_root)
os.environ.setdefault("CREWAI_STORAGE_DIR", "catalyst")

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from crew.pipeline import run_pipeline

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Talent Scouting Agent API",
    description="AI-powered backend for talent scouting and candidate engagement",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


# Pydantic Models
class JDRequest(BaseModel):
    """Request model for job description analysis"""
    job_description: str


# Routes
@app.get("/")
def root():
    """Health check endpoint"""
    return {
        "status": "Talent Scouting Agent is running",
        "version": "1.0.0"
    }


@app.post("/analyze")
def analyze(request: JDRequest):
    """
    Analyze a job description and return top 5 ranked candidates.
    
    Args:
        request: JDRequest with job_description field
    
    Returns:
        List of top 5 candidates with match_score, interest_score, and combined_score
    """
    try:
        if not request.job_description or request.job_description.strip() == "":
            raise HTTPException(
                status_code=400,
                detail="job_description cannot be empty"
            )
        
        results = run_pipeline(request.job_description)
        
        return {
            "status": "success",
            "candidates": results
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error analyzing job description: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
