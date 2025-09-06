from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
from app.db import get_supabase
from app.models.schemas import ActionPlanRequest, ActionPlanResponse
from app.services.action_plan import ActionPlanService
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize action plan service
action_plan_service = ActionPlanService()

@router.post("/generate", response_model=ActionPlanResponse)
async def generate_action_plan(
    request: ActionPlanRequest,
    supabase = Depends(get_supabase)
):
    """Generate AI-powered action plan for improving hiring process"""
    try:
        # Get job data for context
        job_result = supabase.table("jobs").select("*").eq("id", str(request.job_id)).execute()
        
        if not job_result.data:
            raise HTTPException(status_code=404, detail="Job not found")
        
        job = job_result.data[0]
        
        # Get diversity metrics for this job
        diversity_result = supabase.table("diversity_metrics").select("*").eq("job_id", str(request.job_id)).execute()
        
        # Get bias flags for this job
        bias_result = supabase.table("recruiter_actions").select("*").eq("job_id", str(request.job_id)).eq("bias_flag", True).execute()
        
        # Build context data
        context_data = {
            "job": job,
            "diversity_metrics": diversity_result.data[0] if diversity_result.data else None,
            "bias_flags_count": len(bias_result.data),
            "additional_context": request.context_data or {}
        }
        
        # Generate action plan
        action_plan = await action_plan_service.generate_action_plan(
            str(request.job_id), 
            context_data
        )
        
        return action_plan
    
    except Exception as e:
        logger.error(f"Error generating action plan: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate action plan: {str(e)}")

@router.get("/recommendations/{job_id}")
async def get_contextual_recommendations(
    job_id: str,
    supabase = Depends(get_supabase)
):
    """Get contextual recommendations based on current job metrics"""
    try:
        # Get diversity metrics
        diversity_result = supabase.table("diversity_metrics").select("*").eq("job_id", job_id).execute()
        
        # Get bias flags
        bias_result = supabase.table("recruiter_actions").select("*").eq("job_id", job_id).eq("bias_flag", True).execute()
        
        # Get hiring velocity (candidates processed in last 30 days)
        candidates_result = supabase.table("candidates").select("id").gte("created_at", "now() - interval '30 days'").execute()
        
        diversity_score = 0.5  # Default
        if diversity_result.data:
            diversity_score = diversity_result.data[0].get("diversity_score", 0.5)
        
        bias_flags = []
        for action in bias_result.data:
            if action.get("reason"):
                # Extract bias type from reason
                reason = action["reason"].lower()
                if "overqualified" in reason or "underqualified" in reason:
                    bias_flags.append("experience")
                elif "cultural fit" in reason or "personality" in reason:
                    bias_flags.append("cultural")
                else:
                    bias_flags.append("general")
        
        hiring_velocity = len(candidates_result.data) if candidates_result.data else 0
        
        # Generate contextual recommendations
        recommendations = await action_plan_service.generate_contextual_recommendations(
            diversity_score,
            list(set(bias_flags)),  # Remove duplicates
            hiring_velocity
        )
        
        return {
            "job_id": job_id,
            "diversity_score": diversity_score,
            "bias_flags": list(set(bias_flags)),
            "hiring_velocity": hiring_velocity,
            "recommendations": recommendations
        }
    
    except Exception as e:
        logger.error(f"Error getting contextual recommendations: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get recommendations: {str(e)}")

@router.get("/metrics/{job_id}")
async def get_action_plan_metrics(
    job_id: str,
    supabase = Depends(get_supabase)
):
    """Get metrics for action plan effectiveness"""
    try:
        # Get job data
        job_result = supabase.table("jobs").select("*").eq("id", job_id).execute()
        
        if not job_result.data:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Get diversity metrics
        diversity_result = supabase.table("diversity_metrics").select("*").eq("job_id", job_id).execute()
        
        # Get recent recruiter actions
        actions_result = supabase.table("recruiter_actions").select("*").eq("job_id", job_id).order("created_at", desc=True).limit(10).execute()
        
        # Get scoring results
        scoring_result = supabase.table("scoring_results").select("*").eq("job_id", job_id).execute()
        
        # Calculate metrics
        total_candidates = len(scoring_result.data) if scoring_result.data else 0
        bias_actions = len([a for a in actions_result.data if a.get("bias_flag", False)]) if actions_result.data else 0
        diversity_score = diversity_result.data[0].get("diversity_score", 0.5) if diversity_result.data else 0.5
        
        # Calculate improvement potential
        improvement_areas = []
        if diversity_score < 0.7:
            improvement_areas.append("diversity")
        if bias_actions > 2:
            improvement_areas.append("bias_reduction")
        if total_candidates < 5:
            improvement_areas.append("candidate_attraction")
        
        return {
            "job_id": job_id,
            "job_title": job_result.data[0].get("title", "Unknown"),
            "metrics": {
                "total_candidates": total_candidates,
                "bias_actions_count": bias_actions,
                "diversity_score": diversity_score,
                "improvement_areas": improvement_areas
            },
            "recommendations": {
                "priority": "high" if len(improvement_areas) > 2 else "medium" if len(improvement_areas) > 0 else "low",
                "focus_areas": improvement_areas
            }
        }
    
    except Exception as e:
        logger.error(f"Error getting action plan metrics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")

