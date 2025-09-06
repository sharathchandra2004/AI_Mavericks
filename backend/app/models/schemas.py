from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID

# Candidate models
class CandidateBase(BaseModel):
    name: str
    email: Optional[str] = None
    skills: List[str] = []
    gender: Optional[str] = None
    experience: Optional[int] = None
    education: Optional[str] = None

class CandidateCreate(CandidateBase):
    parsed_resume: Optional[Dict[str, Any]] = None
    resume_url: Optional[str] = None

class CandidateResponse(CandidateBase):
    id: UUID
    parsed_resume: Optional[Dict[str, Any]] = None
    resume_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

# Job models
class JobBase(BaseModel):
    title: str
    company: Optional[str] = None
    required_skills: List[str] = []
    description: Optional[str] = None
    experience_required: Optional[int] = None
    location: Optional[str] = None
    salary_range: Optional[str] = None

class JobCreate(JobBase):
    pass

class JobResponse(JobBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

# Scoring models
class ScoringRequest(BaseModel):
    candidate_id: UUID
    job_id: UUID

class BiasFlags(BaseModel):
    gender_bias: bool = False
    experience_bias: bool = False
    education_bias: bool = False

class ScoringExplanation(BaseModel):
    top_skills: List[str] = []
    missing_skills: List[str] = []
    experience_match: str = ""

class ScoringResult(BaseModel):
    candidate_id: UUID
    job_id: UUID
    overall_score: float
    skill_match_score: float
    experience_score: float
    bias_flags: BiasFlags
    explanation: ScoringExplanation

class ScoringResponse(ScoringResult):
    id: UUID
    created_at: datetime

# Dashboard models
class GenderDistribution(BaseModel):
    Male: float = 0.0
    Female: float = 0.0
    Non_binary: float = 0.0

class ExperienceDistribution(BaseModel):
    junior: float = 0.0  # 0-2 years
    mid: float = 0.0     # 3-5 years
    senior: float = 0.0  # 6+ years

class DiversityMetrics(BaseModel):
    job_id: UUID
    gender_distribution: GenderDistribution
    experience_distribution: ExperienceDistribution
    diversity_score: float
    risk_level: str  # low, medium, high

class DashboardStats(BaseModel):
    total_candidates: int
    total_jobs: int
    avg_diversity_score: float
    high_risk_jobs: int
    recent_applications: int

class RiskHeatmapData(BaseModel):
    job_title: str
    risk_level: str
    diversity_score: float
    candidate_count: int

# Feedback models
class RecruiterActionCreate(BaseModel):
    candidate_id: UUID
    job_id: UUID
    action: str  # shortlist, interview, override_accept, override_reject
    reason: Optional[str] = None

class RecruiterActionResponse(BaseModel):
    id: UUID
    recruiter_id: UUID
    candidate_id: UUID
    job_id: UUID
    action: str
    reason: Optional[str] = None
    bias_flag: bool
    created_at: datetime

# Chat models
class ChatMessage(BaseModel):
    message: str
    candidate_id: Optional[UUID] = None

class ChatResponse(BaseModel):
    response: str
    sentiment_score: float
    intent: str

class ChatLogResponse(BaseModel):
    id: UUID
    user_id: Optional[UUID] = None
    candidate_id: Optional[UUID] = None
    message: str
    response: Optional[str] = None
    sentiment_score: Optional[float] = None
    intent: Optional[str] = None
    created_at: datetime

# Action Plan models
class ActionPlanRequest(BaseModel):
    job_id: UUID
    context_data: Optional[Dict[str, Any]] = None

class ActionPlanResponse(BaseModel):
    recommendations: List[str]
    priority_actions: List[str]
    diversity_improvements: List[str]
    bias_mitigation_steps: List[str]

# File upload models
class FileUploadResponse(BaseModel):
    filename: str
    file_url: str
    parsed_data: Optional[Dict[str, Any]] = None
    message: str
