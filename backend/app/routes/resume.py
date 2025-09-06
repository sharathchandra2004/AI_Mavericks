from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from typing import List
import uuid
from app.db import get_supabase
from app.models.schemas import (
    CandidateCreate, CandidateResponse, JobCreate, JobResponse, 
    FileUploadResponse
)
from app.services.parser import ResumeParser
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize parser
resume_parser = ResumeParser()

@router.post("/upload", response_model=FileUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    supabase = Depends(get_supabase)
):
    """Upload and parse a resume file"""
    try:
        # Validate file type
        if not file.filename.lower().endswith(('.pdf', '.doc', '.docx')):
            raise HTTPException(status_code=400, detail="Only PDF and DOC files are supported")
        
        # Read file content
        content = await file.read()
        
        # Parse resume
        parsed_data = await resume_parser.parse_resume(content, file.filename)
        
        # For demo, we'll use a mock file URL
        file_url = f"https://storage.example.com/resumes/{uuid.uuid4()}-{file.filename}"
        
        return FileUploadResponse(
            filename=file.filename,
            file_url=file_url,
            parsed_data=parsed_data,
            message="Resume uploaded and parsed successfully"
        )
    
    except Exception as e:
        logger.error(f"Error uploading resume: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to upload resume: {str(e)}")

@router.post("/candidates", response_model=CandidateResponse)
async def create_candidate(
    candidate: CandidateCreate,
    supabase = Depends(get_supabase)
):
    """Create a new candidate"""
    try:
        # Insert candidate into database
        result = supabase.table("candidates").insert({
            "name": candidate.name,
            "email": candidate.email,
            "skills": candidate.skills,
            "gender": candidate.gender,
            "experience": candidate.experience,
            "education": candidate.education,
            "parsed_resume": candidate.parsed_resume,
            "resume_url": candidate.resume_url
        }).execute()
        
        if not result.data:
            raise HTTPException(status_code=400, detail="Failed to create candidate")
        
        return CandidateResponse(**result.data[0])
    
    except Exception as e:
        logger.error(f"Error creating candidate: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create candidate: {str(e)}")

@router.get("/candidates", response_model=List[CandidateResponse])
async def get_candidates(
    limit: int = 10,
    offset: int = 0,
    supabase = Depends(get_supabase)
):
    """Get all candidates with pagination"""
    try:
        result = supabase.table("candidates").select("*").range(offset, offset + limit - 1).execute()
        return [CandidateResponse(**candidate) for candidate in result.data]
    
    except Exception as e:
        logger.error(f"Error fetching candidates: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch candidates: {str(e)}")

@router.get("/candidates/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    candidate_id: str,
    supabase = Depends(get_supabase)
):
    """Get a specific candidate by ID"""
    try:
        result = supabase.table("candidates").select("*").eq("id", candidate_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Candidate not found")
        
        return CandidateResponse(**result.data[0])
    
    except Exception as e:
        logger.error(f"Error fetching candidate: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch candidate: {str(e)}")

@router.post("/jobs", response_model=JobResponse)
async def create_job(
    job: JobCreate,
    supabase = Depends(get_supabase)
):
    """Create a new job posting"""
    try:
        result = supabase.table("jobs").insert({
            "title": job.title,
            "company": job.company,
            "required_skills": job.required_skills,
            "description": job.description,
            "experience_required": job.experience_required,
            "location": job.location,
            "salary_range": job.salary_range
        }).execute()
        
        if not result.data:
            raise HTTPException(status_code=400, detail="Failed to create job")
        
        return JobResponse(**result.data[0])
    
    except Exception as e:
        logger.error(f"Error creating job: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create job: {str(e)}")

@router.get("/jobs", response_model=List[JobResponse])
async def get_jobs(
    limit: int = 10,
    offset: int = 0,
    supabase = Depends(get_supabase)
):
    """Get all jobs with pagination"""
    try:
        result = supabase.table("jobs").select("*").range(offset, offset + limit - 1).execute()
        return [JobResponse(**job) for job in result.data]
    
    except Exception as e:
        logger.error(f"Error fetching jobs: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch jobs: {str(e)}")

@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: str,
    supabase = Depends(get_supabase)
):
    """Get a specific job by ID"""
    try:
        result = supabase.table("jobs").select("*").eq("id", job_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Job not found")
        
        return JobResponse(**result.data[0])
    
    except Exception as e:
        logger.error(f"Error fetching job: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch job: {str(e)}")
