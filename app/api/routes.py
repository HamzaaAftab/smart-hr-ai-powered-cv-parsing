import uuid
import asyncio
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List

from app.schemas.schemas import CandidateExtractedData, CandidateRankedResponse, AnalysisResponse
from app.services.parser import parse_cv
from app.services.llm import extract_cv_data
from app.services.vector_db import generate_embedding, upsert_cv_to_pinecone, search_matching_cvs
from app.config.firebase_cfg import db

router = APIRouter()

@router.post("/analyze-cvs", response_model=AnalysisResponse)
async def analyze_cvs(jd_text: str = Form(...), files: List[UploadFile] = File(...)):
    """
    Yeh endpoint frontend se aane wali request ko process karega.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No CVs uploaded")

    processed_candidates = []

    # Step 1: Process each CV
    for file in files:
        try:
            # 1a. Parse CV to Text using LlamaParse
            print(f"Parsing CV: {file.filename}")
            cv_text = await parse_cv(file)
            
            if not cv_text or len(cv_text.strip()) == 0:
                print(f"Skipping {file.filename} - No text extracted")
                continue

            # 1b. Extract structured data using LLM
            print(f"Extracting data using LLM for: {file.filename}")
            extracted_data_dict = await extract_cv_data(cv_text)
            
            # Parse dict into Pydantic model for validation
            candidate_data = CandidateExtractedData(**extracted_data_dict)

            # 1c. Create a unique ID for this candidate
            cv_id = str(uuid.uuid4())
            
            # Prepare metadata for Pinecone and Firebase
            # Pinecone metadata mein hum list of strings pass kar sakte hain, 
            # par agar issue aaye tow string mein convert kar lena chahiye.
            metadata = {
                "candidate_name": candidate_data.candidate_name,
                "total_experience_years": candidate_data.total_experience_years,
                "core_skills": ", ".join(candidate_data.core_skills),
                "education": candidate_data.education
            }

            # 1d. Upsert Vector Embeddings to Pinecone
            print(f"Upserting to Pinecone for: {file.filename}")
            await upsert_cv_to_pinecone(cv_id, cv_text, metadata)

            # 1e. Save to Firebase
            if db:
                print(f"Saving to Firebase for: {file.filename}")
                db.collection("candidates").document(cv_id).set(metadata)

            processed_candidates.append(cv_id)

        except Exception as e:
            print(f"Error processing {file.filename}: {e}")
            # Hum ek fail hone pe loop nahi rokenge taake baqi CVs process ho jayein
            continue

    if not processed_candidates:
         raise HTTPException(status_code=500, detail="Kissi bhi CV ko process nahi kiya ja saka.")

    # Step 2: Match JD against processed CVs in Pinecone
    try:
        print("Matching JD against processed CVs...")
        results = await search_matching_cvs(jd_text, top_k=len(files))
        
        ranked_candidates = []
        if results and hasattr(results, 'matches'):
            for match in results.matches:
                # Score ko percentage mein convert karte hain
                score_percentage = round(match.score * 100, 2)
                
                meta = match.metadata
                ranked_candidates.append(CandidateRankedResponse(
                    candidate_id=match.id,
                    candidate_name=meta.get("candidate_name", "Unknown"),
                    score=score_percentage,
                    core_skills=[skill.strip() for skill in meta.get("core_skills", "").split(",") if skill.strip()],
                    total_experience_years=float(meta.get("total_experience_years", 0)),
                    education=meta.get("education", "")
                ))
                
        return AnalysisResponse(
            job_description=jd_text,
            total_processed=len(processed_candidates),
            ranked_candidates=ranked_candidates
        )

    except Exception as e:
         print(f"Error matching JD: {e}")
         raise HTTPException(status_code=500, detail="Failed to rank candidates")
