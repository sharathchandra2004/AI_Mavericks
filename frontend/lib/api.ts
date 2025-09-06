import axios from 'axios'
import { API_BASE_URL } from './utils'

// Create axios instance with base configuration
const api = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor for adding auth tokens
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('auth_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// API Types
export interface DashboardStats {
  total_candidates: number
  total_jobs: number
  avg_diversity_score: number
  high_risk_jobs: number
  recent_applications: number
}

export interface BiasAlert {
  id: string
  action: string
  reason: string
  created_at: string
  severity: "high" | "medium" | "low"
}

export interface RiskHeatmapData {
  job_title: string
  risk_level: "low" | "medium" | "high"
  diversity_score: number
  candidate_count: number
}

export interface Candidate {
  id: string
  name: string
  email: string
  skills: string[]
  gender: string
  experience: number
  education: string
  parsed_resume: any
  resume_url: string
  created_at: string
  updated_at: string
}

export interface Job {
  id: string
  title: string
  company: string
  required_skills: string[]
  description: string
  experience_required: number
  location: string
  salary_range: string
  created_at: string
  updated_at: string
}

export interface ScoringResult {
  id: string
  candidate_id: string
  job_id: string
  overall_score: number
  skill_match_score: number
  experience_score: number
  bias_flags: {
    gender_bias: boolean
    experience_bias: boolean
    education_bias: boolean
  }
  explanation: {
    top_skills: string[]
    missing_skills: string[]
    experience_match: string
  }
  created_at: string
}

export interface ActionPlan {
  recommendations: string[]
  priority_actions: string[]
  diversity_improvements: string[]
  bias_mitigation_steps: string[]
}

// Dashboard API
export const dashboardApi = {
  getStats: async (): Promise<DashboardStats> => {
    const response = await api.get('/dashboard/stats')
    return response.data
  },

  getBiasAlerts: async (): Promise<{ alerts: BiasAlert[], total_count: number, high_severity_count: number }> => {
    const response = await api.get('/dashboard/bias-alerts')
    return response.data
  },

  getRiskHeatmap: async (): Promise<RiskHeatmapData[]> => {
    const response = await api.get('/dashboard/risk-heatmap')
    return response.data
  },

  getDiversityMetrics: async (jobId: string) => {
    const response = await api.get(`/dashboard/diversity/${jobId}`)
    return response.data
  },

  getSentimentTrends: async (days: number = 30) => {
    const response = await api.get(`/dashboard/sentiment-trends?days=${days}`)
    return response.data
  }
}

// Resume & Job API
export const resumeApi = {
  uploadResume: async (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await api.post('/resume/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  getCandidates: async (limit: number = 10, offset: number = 0): Promise<Candidate[]> => {
    const response = await api.get(`/resume/candidates?limit=${limit}&offset=${offset}`)
    return response.data
  },

  getCandidate: async (candidateId: string): Promise<Candidate> => {
    const response = await api.get(`/resume/candidates/${candidateId}`)
    return response.data
  },

  createCandidate: async (candidate: Partial<Candidate>): Promise<Candidate> => {
    const response = await api.post('/resume/candidates', candidate)
    return response.data
  },

  getJobs: async (limit: number = 10, offset: number = 0): Promise<Job[]> => {
    const response = await api.get(`/resume/jobs?limit=${limit}&offset=${offset}`)
    return response.data
  },

  getJob: async (jobId: string): Promise<Job> => {
    const response = await api.get(`/resume/jobs/${jobId}`)
    return response.data
  },

  createJob: async (job: Partial<Job>): Promise<Job> => {
    const response = await api.post('/resume/jobs', job)
    return response.data
  }
}

// Scoring API
export const scoringApi = {
  scoreCandidate: async (candidateId: string, jobId: string): Promise<ScoringResult> => {
    const response = await api.post('/scoring/score', {
      candidate_id: candidateId,
      job_id: jobId
    })
    return response.data
  },

  getScoringResult: async (candidateId: string, jobId: string): Promise<ScoringResult> => {
    const response = await api.get(`/scoring/results/${candidateId}/${jobId}`)
    return response.data
  },

  getJobScoringResults: async (jobId: string, limit: number = 20): Promise<ScoringResult[]> => {
    const response = await api.get(`/scoring/results/job/${jobId}?limit=${limit}`)
    return response.data
  },

  batchScoreCandidates: async (jobId: string, candidateIds?: string[]) => {
    const response = await api.post('/scoring/batch-score', {
      job_id: jobId,
      candidate_ids: candidateIds
    })
    return response.data
  }
}

// Feedback API
export const feedbackApi = {
  createRecruiterAction: async (action: {
    candidate_id: string
    job_id: string
    action: string
    reason?: string
  }) => {
    const response = await api.post('/feedback/action', action)
    return response.data
  },

  getRecruiterActions: async (recruiterId?: string, jobId?: string, limit: number = 20) => {
    const params = new URLSearchParams()
    if (recruiterId) params.append('recruiter_id', recruiterId)
    if (jobId) params.append('job_id', jobId)
    params.append('limit', limit.toString())
    
    const response = await api.get(`/feedback/actions?${params}`)
    return response.data
  },

  getBiasFlaggedActions: async () => {
    const response = await api.get('/feedback/bias-flags')
    return response.data
  },

  overrideBiasFlag: async (actionId: string, overrideReason: string) => {
    const response = await api.post(`/feedback/override/${actionId}`, {
      override_reason: overrideReason
    })
    return response.data
  },

  getFeedbackLoopData: async (jobId: string) => {
    const response = await api.get(`/feedback/feedback-loop/${jobId}`)
    return response.data
  }
}

// Action Plan API
export const actionPlanApi = {
  generateActionPlan: async (jobId: string, contextData?: any): Promise<ActionPlan> => {
    const response = await api.post('/action-plan/generate', {
      job_id: jobId,
      context_data: contextData
    })
    return response.data
  },

  getContextualRecommendations: async (jobId: string) => {
    const response = await api.get(`/action-plan/recommendations/${jobId}`)
    return response.data
  },

  getActionPlanMetrics: async (jobId: string) => {
    const response = await api.get(`/action-plan/metrics/${jobId}`)
    return response.data
  }
}

// Chatbot API
export const chatbotApi = {
  sendMessage: async (message: string, candidateId?: string) => {
    const response = await api.post('/bot/chat', {
      message,
      candidate_id: candidateId
    })
    return response.data
  },

  getChatHistory: async (candidateId: string, limit: number = 20) => {
    const response = await api.get(`/bot/chat-history/${candidateId}?limit=${limit}`)
    return response.data
  },

  getSentimentAnalysis: async (days: number = 7) => {
    const response = await api.get(`/bot/sentiment-analysis?days=${days}`)
    return response.data
  }
}

export default api

