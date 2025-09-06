from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.db import get_supabase
from app.models.schemas import RecruiterActionCreate, RecruiterActionResponse
import uuid
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/action", response_model=RecruiterActionResponse)
async def create_recruiter_action(
    action: RecruiterActionCreate,
    recruiter_id: str = "demo-recruiter-id",  # In real app, get from JWT
    supabase = Depends(get_supabase)
):
    """Record a recruiter action (human-in-the-loop feedback)"""
    try:
        # Check if this action might indicate bias
        bias_flag = detect_potential_bias(action)
        
        # Insert recruiter action
        result = supabase.table("recruiter_actions").insert({
            "recruiter_id": recruiter_id,
            "candidate_id": str(action.candidate_id),
            "job_id": str(action.job_id),
            "action": action.action,
            "reason": action.reason,
            "bias_flag": bias_flag
        }).execute()
        
        if not result.data:
            raise HTTPException(status_code=400, detail="Failed to record action")
        
        return RecruiterActionResponse(**result.data[0])
    
    except Exception as e:
        logger.error(f"Error creating recruiter action: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to record action: {str(e)}")

@router.get("/actions", response_model=List[RecruiterActionResponse])
async def get_recruiter_actions(
    recruiter_id: str = None,
    job_id: str = None,
    limit: int = 20,
    supabase = Depends(get_supabase)
):
    """Get recruiter actions with optional filters"""
    try:
        query = supabase.table("recruiter_actions").select("*")
        
        if recruiter_id:
            query = query.eq("recruiter_id", recruiter_id)
        if job_id:
            query = query.eq("job_id", job_id)
        
        result = query.order("created_at", desc=True).limit(limit).execute()
        return [RecruiterActionResponse(**action) for action in result.data]
    
    except Exception as e:
        logger.error(f"Error fetching recruiter actions: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch actions: {str(e)}")

@router.get("/bias-flags", response_model=List[RecruiterActionResponse])
async def get_bias_flagged_actions(
    supabase = Depends(get_supabase)
):
    """Get all actions flagged for potential bias"""
    try:
        result = supabase.table("recruiter_actions").select("*").eq("bias_flag", True).order("created_at", desc=True).execute()
        return [RecruiterActionResponse(**action) for action in result.data]
    
    except Exception as e:
        logger.error(f"Error fetching bias-flagged actions: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch bias flags: {str(e)}")

@router.post("/override/{action_id}")
async def override_bias_flag(
    action_id: str,
    override_reason: str,
    supabase = Depends(get_supabase)
):
    """Override a bias flag with justification"""
    try:
        # Update the action to remove bias flag
        result = supabase.table("recruiter_actions").update({
            "bias_flag": False,
            "reason": f"{override_reason} (Bias flag overridden)"
        }).eq("id", action_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Action not found")
        
        return {"message": "Bias flag overridden successfully", "action_id": action_id}
    
    except Exception as e:
        logger.error(f"Error overriding bias flag: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to override bias flag: {str(e)}")

@router.get("/feedback-loop/{job_id}")
async def get_feedback_loop_data(
    job_id: str,
    supabase = Depends(get_supabase)
):
    """Get feedback loop data for retraining models"""
    try:
        # Get all actions for this job
        actions_result = supabase.table("recruiter_actions").select("*").eq("job_id", job_id).execute()
        
        # Get scoring results for comparison
        scores_result = supabase.table("scoring_results").select("*").eq("job_id", job_id).execute()
        
        # Analyze discrepancies between AI scores and human decisions
        discrepancies = []
        overrides = []
        
        for action in actions_result.data:
            if action["action"] in ["override_accept", "override_reject"]:
                overrides.append({
                    "candidate_id": action["candidate_id"],
                    "action": action["action"],
                    "reason": action["reason"],
                    "bias_flag": action["bias_flag"]
                })
        
        return {
            "job_id": job_id,
            "total_actions": len(actions_result.data),
            "overrides": overrides,
            "bias_flags_count": len([a for a in actions_result.data if a["bias_flag"]]),
            "feedback_summary": {
                "needs_retraining": len(overrides) > 3,
                "bias_risk": "high" if len([a for a in actions_result.data if a["bias_flag"]]) > 2 else "low"
            }
        }
    
    except Exception as e:
        logger.error(f"Error fetching feedback loop data: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch feedback data: {str(e)}")

def detect_potential_bias(action: RecruiterActionCreate) -> bool:
    """Simple bias detection based on action patterns"""
    # This is a simplified version - in reality, this would use ML models
    bias_keywords = [
        "too old", "too young", "cultural fit", "not a good fit",
        "overqualified", "underqualified", "personality"
    ]
    
    if action.reason:
        reason_lower = action.reason.lower()
        for keyword in bias_keywords:
            if keyword in reason_lower:
                return True
    
    # Flag override actions for manual review
    if action.action in ["override_accept", "override_reject"]:
        return True
    
    return False
