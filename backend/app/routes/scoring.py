from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.db import get_supabase
from app.models.schemas import (
    ScoringRequest, ScoringResponse, ScoringResult,
    BiasFlags, ScoringExplanation
)
from app.services.skill_gap import SkillGapAnalyzer
from app.services.bias_checker import BiasChecker
from app.services.explainability import ExplainabilityService
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize services
skill_analyzer = SkillGapAnalyzer()
bias_checker = BiasChecker()
explainability_service = ExplainabilityService()

@router.post("/score", response_model=ScoringResponse)
async def score_candidate(
    request: ScoringRequest,
    supabase = Depends(get_supabase)
):
    """Score a candidate for a specific job"""
    try:
        # Get candidate and job data
        candidate_result = supabase.table("candidates").select("*").eq("id", str(request.candidate_id)).execute()
        job_result = supabase.table("jobs").select("*").eq("id", str(request.job_id)).execute()
        
        if not candidate_result.data or not job_result.data:
            raise HTTPException(status_code=404, detail="Candidate or job not found")
        
        candidate = candidate_result.data[0]
        job = job_result.data[0]
        
        # Calculate skill match score
        skill_score = await skill_analyzer.calculate_skill_match(
            candidate["skills"], job["required_skills"]
        )
        
        # Calculate experience score
        experience_score = calculate_experience_score(
            candidate.get("experience", 0), job.get("experience_required", 0)
        )
        
        # Check for bias
        bias_flags = await bias_checker.check_bias(candidate, job)
        
        # Calculate overall score
        overall_score = (skill_score * 0.6) + (experience_score * 0.4)
        
        # Generate explanation
        explanation = await explainability_service.generate_explanation(
            candidate, job, skill_score, experience_score
        )
        
        # Save scoring result
        scoring_data = {
            "candidate_id": str(request.candidate_id),
            "job_id": str(request.job_id),
            "overall_score": overall_score,
            "skill_match_score": skill_score,
            "experience_score": experience_score,
            "bias_flags": bias_flags.dict(),
            "explanation": explanation.dict()
        }
        
        result = supabase.table("scoring_results").insert(scoring_data).execute()
        
        if not result.data:
            raise HTTPException(status_code=400, detail="Failed to save scoring result")
        
        return ScoringResponse(**result.data[0])
    
    except Exception as e:
        logger.error(f"Error scoring candidate: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to score candidate: {str(e)}")

@router.get("/results/{candidate_id}/{job_id}", response_model=ScoringResponse)
async def get_scoring_result(
    candidate_id: str,
    job_id: str,
    supabase = Depends(get_supabase)
):
    """Get existing scoring result for a candidate-job pair"""
    try:
        result = supabase.table("scoring_results").select("*").eq("candidate_id", candidate_id).eq("job_id", job_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Scoring result not found")
        
        return ScoringResponse(**result.data[0])
    
    except Exception as e:
        logger.error(f"Error fetching scoring result: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch scoring result: {str(e)}")

@router.get("/results/job/{job_id}", response_model=List[ScoringResponse])
async def get_job_scoring_results(
    job_id: str,
    limit: int = 20,
    supabase = Depends(get_supabase)
):
    """Get all scoring results for a specific job"""
    try:
        result = supabase.table("scoring_results").select("*").eq("job_id", job_id).order("overall_score", desc=True).limit(limit).execute()
        return [ScoringResponse(**score) for score in result.data]
    
    except Exception as e:
        logger.error(f"Error fetching job scoring results: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch job scoring results: {str(e)}")

@router.post("/batch-score")
async def batch_score_candidates(
    job_id: str,
    candidate_ids: List[str] = None,
    supabase = Depends(get_supabase)
):
    """Score multiple candidates for a job"""
    try:
        # If no candidate IDs provided, score all candidates
        if not candidate_ids:
            candidates_result = supabase.table("candidates").select("id").execute()
            candidate_ids = [c["id"] for c in candidates_result.data]
        
        results = []
        for candidate_id in candidate_ids:
            try:
                request = ScoringRequest(candidate_id=candidate_id, job_id=job_id)
                result = await score_candidate(request, supabase)
                results.append(result)
            except Exception as e:
                logger.warning(f"Failed to score candidate {candidate_id}: {e}")
                continue
        
        return {
            "message": f"Scored {len(results)} candidates successfully",
            "results": results
        }
    
    except Exception as e:
        logger.error(f"Error in batch scoring: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to batch score candidates: {str(e)}")

def calculate_experience_score(candidate_exp: int, required_exp: int) -> float:
    """Calculate experience match score"""
    if required_exp == 0:
        return 1.0
    
    if candidate_exp >= required_exp:
        # Bonus for more experience, but with diminishing returns
        excess = candidate_exp - required_exp
        bonus = min(excess * 0.05, 0.2)  # Max 20% bonus
        return min(1.0 + bonus, 1.0)
    else:
        # Penalty for less experience
        deficit = required_exp - candidate_exp
        penalty = deficit * 0.15
        return max(0.0, 1.0 - penalty)
