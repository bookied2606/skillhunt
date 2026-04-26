"""
CrewAI Agents for Talent Scouting and Engagement.
"""

import os
from crewai import Agent
from crewai_tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from tools.jd_parser import parse_job_description
from tools.candidate_matcher import match_candidates
from tools.conversation_simulator import simulate_conversation
from tools.interest_scorer import score_candidate_interest


# Configure Gemini LLM for CrewAI
gemini_llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.7,
    convert_system_message_to_human=True
)


# Agent 1: Talent Scout Agent
talent_scout_agent = Agent(
    role="Senior Talent Scout",
    goal="Parse job descriptions accurately and find the best matching candidates from the database",
    backstory="You are an experienced recruiter with 10 years of experience. You are great at understanding job requirements and finding the perfect candidates.",
    tools=[parse_job_description, match_candidates],
    llm=gemini_llm,
    verbose=True,
    allow_delegation=False
)


# Agent 2: Engagement Agent
engagement_agent = Agent(
    role="Candidate Engagement Specialist",
    goal="Engage with candidates in a natural human way and accurately assess their interest level",
    backstory="You are a friendly and persuasive talent engagement specialist. You know how to have natural conversations and gauge genuine interest from candidates.",
    tools=[simulate_conversation, score_candidate_interest],
    llm=gemini_llm,
    verbose=True,
    allow_delegation=False
)
