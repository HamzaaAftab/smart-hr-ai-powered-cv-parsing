from pydantic import BaseModel, Field
from typing import List, Optional

class CandidateExtractedData(BaseModel):
    """
    Yeh model LLM se extract hone walay JSON data ke structure ko define karta hai.
    """
    candidate_name: str
    total_experience_years: float
    core_skills: List[str]
    education: str

class CandidateRankedResponse(BaseModel):
    """
    Yeh model frontend ko wapis bheje jane walay ek candidate ka structure hai.
    Jismein uski score (percentage) shamil hogi.
    """
    candidate_id: str
    candidate_name: str
    score: float = Field(..., description="Cosine similarity score converted to percentage")
    core_skills: List[str]
    total_experience_years: float
    education: str

class AnalysisResponse(BaseModel):
    """
    Yeh final response hai jo hum /analyze-cvs endpoint se frontend ko bhejenge.
    """
    job_description: str
    total_processed: int
    ranked_candidates: List[CandidateRankedResponse]
