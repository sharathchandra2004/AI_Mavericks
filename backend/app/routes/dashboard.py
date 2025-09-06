from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any
from app.db import get_supabase
from app.models.schemas import (
    DashboardStats, DiversityMetrics, RiskHeatmapData,
    GenderDistribution, ExperienceDistribution
)
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(supabase = Depends(get_supabase)):
    """Get overall dashboard statistics"""
    try:
        # Get total candidates
        candidates_result = supabase.table("candidates").select("id", count="exact").execute()
        total_candidates = candidates_result.count or 0
        
        # Get total jobs
        jobs_result = supabase.table("jobs").select("id", count="exact").execute()
        total_jobs = jobs_result.count or 0
        
        # Get diversity metrics
        diversity_result = supabase.table("diversity_metrics").select("diversity_score", "risk_level").execute()
        
        avg_diversity_score = 0.0
        high_risk_jobs = 0
        
        if diversity_result.data:
            scores = [d["diversity_score"] for d in diversity_result.data if d["diversity_score"]]
            avg_diversity_score = sum(scores) / len(scores) if scores else 0.0
            high_risk_jobs = len([d for d in diversity_result.data if d["risk_level"] == "high"])
        
        # Get recent applications (last 7 days)
        recent_candidates = supabase.table("candidates").select("id").gte("created_at", "now() - interval '7 days'").execute()
        recent_applications = len(recent_candidates.data) if recent_candidates.data else 0
        
        return DashboardStats(
            total_candidates=total_candidates,
            total_jobs=total_jobs,
            avg_diversity_score=round(avg_diversity_score, 2),
            high_risk_jobs=high_risk_jobs,
            recent_applications=recent_applications
        )
    
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch dashboard stats: {str(e)}")

@router.get("/diversity/{job_id}", response_model=DiversityMetrics)
async def get_job_diversity_metrics(
    job_id: str,
    supabase = Depends(get_supabase)
):
    """Get diversity metrics for a specific job"""
    try:
        result = supabase.table("diversity_metrics").select("*").eq("job_id", job_id).execute()
        
        if not result.data:
            # Generate mock diversity metrics if none exist
            return generate_mock_diversity_metrics(job_id)
        
        data = result.data[0]
        return DiversityMetrics(
            job_id=data["job_id"],
            gender_distribution=GenderDistribution(**data["gender_distribution"]),
            experience_distribution=ExperienceDistribution(**data["experience_distribution"]),
            diversity_score=data["diversity_score"],
            risk_level=data["risk_level"]
        )
    
    except Exception as e:
        logger.error(f"Error fetching diversity metrics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch diversity metrics: {str(e)}")

@router.get("/risk-heatmap", response_model=List[RiskHeatmapData])
async def get_risk_heatmap(supabase = Depends(get_supabase)):
    """Get risk heatmap data for all jobs"""
    try:
        # Join jobs and diversity_metrics tables
        query = """
        SELECT 
            j.title,
            dm.diversity_score,
            dm.risk_level,
            COUNT(sr.candidate_id) as candidate_count
        FROM jobs j
        LEFT JOIN diversity_metrics dm ON j.id = dm.job_id
        LEFT JOIN scoring_results sr ON j.id = sr.job_id
        GROUP BY j.id, j.title, dm.diversity_score, dm.risk_level
        """
        
        # For demo purposes, return mock data
        mock_data = [
            RiskHeatmapData(
                job_title="Senior ML Engineer",
                risk_level="medium",
                diversity_score=0.72,
                candidate_count=15
            ),
            RiskHeatmapData(
                job_title="Full Stack Developer",
                risk_level="high",
                diversity_score=0.65,
                candidate_count=23
            ),
            RiskHeatmapData(
                job_title="Backend Engineer",
                risk_level="low",
                diversity_score=0.78,
                candidate_count=18
            ),
            RiskHeatmapData(
                job_title="Frontend Developer",
                risk_level="medium",
                diversity_score=0.70,
                candidate_count=12
            ),
            RiskHeatmapData(
                job_title="DevOps Engineer",
                risk_level="high",
                diversity_score=0.58,
                candidate_count=8
            )
        ]
        
        return mock_data
    
    except Exception as e:
        logger.error(f"Error fetching risk heatmap: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch risk heatmap: {str(e)}")

@router.get("/sentiment-trends")
async def get_sentiment_trends(
    days: int = 30,
    supabase = Depends(get_supabase)
):
    """Get sentiment trends from chat logs"""
    try:
        # Get sentiment data from chat logs
        result = supabase.table("chat_logs").select("sentiment_score", "created_at").gte("created_at", f"now() - interval '{days} days'").execute()
        
        if not result.data:
            # Return mock sentiment data
            return {
                "average_sentiment": 0.65,
                "trend": "improving",
                "daily_averages": [
                    {"date": "2024-01-01", "sentiment": 0.6},
                    {"date": "2024-01-02", "sentiment": 0.65},
                    {"date": "2024-01-03", "sentiment": 0.7},
                    {"date": "2024-01-04", "sentiment": 0.68},
                    {"date": "2024-01-05", "sentiment": 0.72}
                ]
            }
        
        # Calculate average sentiment
        sentiments = [log["sentiment_score"] for log in result.data if log["sentiment_score"] is not None]
        avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0.0
        
        return {
            "average_sentiment": round(avg_sentiment, 2),
            "trend": "stable" if avg_sentiment > 0.5 else "declining",
            "total_interactions": len(result.data)
        }
    
    except Exception as e:
        logger.error(f"Error fetching sentiment trends: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch sentiment trends: {str(e)}")

@router.get("/bias-alerts")
async def get_bias_alerts(supabase = Depends(get_supabase)):
    """Get recent bias alerts from recruiter actions"""
    try:
        result = supabase.table("recruiter_actions").select("*").eq("bias_flag", True).order("created_at", desc=True).limit(10).execute()
        
        alerts = []
        for action in result.data:
            alerts.append({
                "id": action["id"],
                "action": action["action"],
                "reason": action["reason"],
                "created_at": action["created_at"],
                "severity": "high" if action["action"] in ["override_reject", "override_accept"] else "medium"
            })
        
        return {
            "alerts": alerts,
            "total_count": len(alerts),
            "high_severity_count": len([a for a in alerts if a["severity"] == "high"])
        }
    
    except Exception as e:
        logger.error(f"Error fetching bias alerts: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch bias alerts: {str(e)}")

def generate_mock_diversity_metrics(job_id: str) -> DiversityMetrics:
    """Generate mock diversity metrics for demo purposes"""
    return DiversityMetrics(
        job_id=job_id,
        gender_distribution=GenderDistribution(
            Male=0.6,
            Female=0.35,
            Non_binary=0.05
        ),
        experience_distribution=ExperienceDistribution(
            junior=0.3,
            mid=0.45,
            senior=0.25
        ),
        diversity_score=0.72,
        risk_level="medium"
    )
