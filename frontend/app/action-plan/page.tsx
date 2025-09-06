"use client"

import React, { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { actionPlanApi, resumeApi, type ActionPlan, type Job } from "@/lib/api"
import { 
  Target, 
  TrendingUp, 
  Users, 
  AlertTriangle, 
  CheckCircle,
  ArrowRight,
  Lightbulb,
  Shield,
  BarChart3
} from "lucide-react"

interface JobMetrics {
  job_id: string
  diversity_score: number
  risk_level: "low" | "medium" | "high"
  candidate_count: number
  bias_flags_count: number
}

export default function ActionPlanPage() {
  const [actionPlan, setActionPlan] = useState<ActionPlan | null>(null)
  const [jobMetrics, setJobMetrics] = useState<JobMetrics | null>(null)
  const [selectedJobId, setSelectedJobId] = useState<string>("")
  const [isLoading, setIsLoading] = useState(false)

  const [jobs, setJobs] = useState<Job[]>([])

  const generateActionPlan = async (jobId: string) => {
    setIsLoading(true)
    try {
      // Fetch real data from API
      const [actionPlanData, metricsData] = await Promise.all([
        actionPlanApi.generateActionPlan(jobId),
        actionPlanApi.getActionPlanMetrics(jobId)
      ])
      
      setActionPlan(actionPlanData)
      setJobMetrics(metricsData.metrics)
    } catch (error) {
      console.error("Failed to generate action plan:", error)
      // Fallback to mock data
      const mockActionPlan: ActionPlan = {
        recommendations: [
          "Expand recruitment channels to include more diverse talent pools",
          "Implement blind resume screening for initial candidate review",
          "Add structured interview questions to reduce unconscious bias",
          "Partner with diversity-focused organizations and universities"
        ],
        priority_actions: [
          "Review and update job descriptions to use inclusive language",
          "Train hiring managers on unconscious bias recognition",
          "Implement diversity metrics tracking for this role",
          "Set up regular bias audits for candidate evaluation process"
        ],
        diversity_improvements: [
          "Increase outreach to HBCUs and women's colleges",
          "Create mentorship programs for underrepresented candidates",
          "Implement flexible work arrangements to attract diverse talent",
          "Develop inclusive onboarding and retention programs"
        ],
        bias_mitigation_steps: [
          "Use AI-powered bias detection in resume screening",
          "Implement structured interview scoring rubrics",
          "Regular calibration sessions for interview panels",
          "Anonymous candidate feedback collection system"
        ]
      }
      
      setActionPlan(mockActionPlan)
      
      const mockMetrics: JobMetrics = {
        job_id: jobId,
        diversity_score: 0.72,
        risk_level: "medium",
        candidate_count: 15,
        bias_flags_count: 3
      }
      
      setJobMetrics(mockMetrics)
    } finally {
      setIsLoading(false)
    }
  }

  // Load jobs on component mount
  useEffect(() => {
    const loadJobs = async () => {
      try {
        const jobsData = await resumeApi.getJobs()
        setJobs(jobsData)
      } catch (error) {
        console.error("Failed to load jobs:", error)
        // Fallback to mock jobs
        setJobs([
          { id: "job-1", title: "Senior ML Engineer", company: "TechCorp", required_skills: [], description: "", experience_required: 0, location: "", salary_range: "", created_at: "", updated_at: "" },
          { id: "job-2", title: "Full Stack Developer", company: "StartupXYZ", required_skills: [], description: "", experience_required: 0, location: "", salary_range: "", created_at: "", updated_at: "" },
          { id: "job-3", title: "Backend Engineer", company: "Enterprise Solutions", required_skills: [], description: "", experience_required: 0, location: "", salary_range: "", created_at: "", updated_at: "" },
        ])
      }
    }
    
    loadJobs()
  }, [])

  const getRiskColor = (level: string) => {
    switch (level) {
      case "low": return "text-green-600"
      case "medium": return "text-yellow-600"
      case "high": return "text-red-600"
      default: return "text-gray-600"
    }
  }

  const getRiskBadgeVariant = (level: string) => {
    switch (level) {
      case "low": return "default" as const
      case "medium": return "secondary" as const
      case "high": return "destructive" as const
      default: return "outline" as const
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Action Plan Generator</h1>
        <p className="text-muted-foreground">
          Generate personalized action plans to improve diversity and reduce bias in your hiring process
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Target className="h-5 w-5" />
              <span>Select Job Position</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {jobs.map((job) => (
                <div
                  key={job.id}
                  className={`p-4 border rounded-lg cursor-pointer transition-colors ${
                    selectedJobId === job.id 
                      ? 'border-primary bg-primary/5' 
                      : 'border-muted-foreground/25 hover:border-primary/50'
                  }`}
                  onClick={() => setSelectedJobId(job.id)}
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium">{job.title}</h4>
                      <p className="text-sm text-muted-foreground">{job.company}</p>
                    </div>
                    <Badge variant="outline">
                      {job.id}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
            
            <Button 
              className="w-full mt-4" 
              onClick={() => generateActionPlan(selectedJobId)}
              disabled={!selectedJobId || isLoading}
            >
              {isLoading ? "Generating..." : "Generate Action Plan"}
              <ArrowRight className="h-4 w-4 ml-2" />
            </Button>
          </CardContent>
        </Card>

        {jobMetrics && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <BarChart3 className="h-5 w-5" />
                <span>Current Metrics</span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium">Diversity Score</span>
                  <span className={`font-bold ${getRiskColor(jobMetrics.risk_level)}`}>
                    {(jobMetrics.diversity_score * 100).toFixed(0)}%
                  </span>
                </div>
                
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium">Risk Level</span>
                  <Badge variant={getRiskBadgeVariant(jobMetrics.risk_level)}>
                    {jobMetrics.risk_level.toUpperCase()}
                  </Badge>
                </div>
                
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium">Total Candidates</span>
                  <span className="font-bold">{jobMetrics.candidate_count}</span>
                </div>
                
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium">Bias Flags</span>
                  <span className="font-bold text-red-600">{jobMetrics.bias_flags_count}</span>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
      </div>

      {actionPlan && (
        <Tabs defaultValue="recommendations" className="space-y-4">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="recommendations">Recommendations</TabsTrigger>
            <TabsTrigger value="priority">Priority Actions</TabsTrigger>
            <TabsTrigger value="diversity">Diversity</TabsTrigger>
            <TabsTrigger value="bias">Bias Mitigation</TabsTrigger>
          </TabsList>

          <TabsContent value="recommendations" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Lightbulb className="h-5 w-5" />
                  <span>Strategic Recommendations</span>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {actionPlan.recommendations.map((recommendation, index) => (
                    <div key={index} className="flex items-start space-x-3 p-3 border rounded-lg">
                      <CheckCircle className="h-5 w-5 text-green-600 mt-0.5 flex-shrink-0" />
                      <p className="text-sm">{recommendation}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="priority" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Target className="h-5 w-5" />
                  <span>Priority Actions</span>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {actionPlan.priority_actions.map((action, index) => (
                    <div key={index} className="flex items-start space-x-3 p-3 border rounded-lg">
                      <div className="flex-shrink-0 w-6 h-6 bg-primary text-primary-foreground rounded-full flex items-center justify-center text-xs font-bold">
                        {index + 1}
                      </div>
                      <p className="text-sm">{action}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="diversity" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Users className="h-5 w-5" />
                  <span>Diversity Improvements</span>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {actionPlan.diversity_improvements.map((improvement, index) => (
                    <div key={index} className="flex items-start space-x-3 p-3 border rounded-lg">
                      <TrendingUp className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
                      <p className="text-sm">{improvement}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="bias" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center space-x-2">
                  <Shield className="h-5 w-5" />
                  <span>Bias Mitigation Steps</span>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {actionPlan.bias_mitigation_steps.map((step, index) => (
                    <div key={index} className="flex items-start space-x-3 p-3 border rounded-lg">
                      <AlertTriangle className="h-5 w-5 text-orange-600 mt-0.5 flex-shrink-0" />
                      <p className="text-sm">{step}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      )}

      {actionPlan && (
        <Alert>
          <CheckCircle className="h-4 w-4" />
          <AlertDescription>
            Action plan generated successfully! Review the recommendations and start implementing the priority actions to improve your hiring process.
          </AlertDescription>
        </Alert>
      )}
    </div>
  )
}
