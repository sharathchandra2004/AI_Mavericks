"use client"

import React, { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { StatsCard } from "@/components/dashboard/StatsCard"
import { DiversityChart } from "@/components/dashboard/DiversityChart"
import { RiskHeatmap } from "@/components/dashboard/RiskHeatmap"
import { BiasAlerts } from "@/components/dashboard/BiasAlerts"
import { dashboardApi, type DashboardStats, type BiasAlert, type RiskHeatmapData } from "@/lib/api"
import { 
  Users, 
  Briefcase, 
  TrendingUp, 
  AlertTriangle,
  Activity,
  Target,
  CheckCircle,
  ArrowRight,
  RefreshCw
} from "lucide-react"

// Types are now imported from api.ts

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [biasAlerts, setBiasAlerts] = useState<BiasAlert[]>([])
  const [riskHeatmapData, setRiskHeatmapData] = useState<RiskHeatmapData[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [lastUpdated, setLastUpdated] = useState<Date>(new Date())

  const fetchDashboardData = async () => {
    setIsLoading(true)
    try {
      // Fetch real data from API
      const [statsData, biasAlertsData, riskHeatmapData] = await Promise.all([
        dashboardApi.getStats(),
        dashboardApi.getBiasAlerts(),
        dashboardApi.getRiskHeatmap()
      ])
      
      setStats(statsData)
      setBiasAlerts(biasAlertsData.alerts)
      setRiskHeatmapData(riskHeatmapData)
      setLastUpdated(new Date())
    } catch (error) {
      console.error("Failed to fetch dashboard data:", error)
      // Fallback to mock data if API fails
      const mockStats: DashboardStats = {
        total_candidates: 247,
        total_jobs: 12,
        avg_diversity_score: 0.72,
        high_risk_jobs: 3,
        recent_applications: 18
      }
      
      const mockBiasAlerts: BiasAlert[] = [
        {
          id: "1",
          action: "override_reject",
          reason: "Candidate seems overqualified for this role",
          created_at: "2024-01-15T10:30:00Z",
          severity: "high"
        },
        {
          id: "2",
          action: "shortlist",
          reason: "Good cultural fit",
          created_at: "2024-01-15T09:15:00Z",
          severity: "medium"
        }
      ]
      
      const mockRiskData: RiskHeatmapData[] = [
        {
          job_title: "Senior ML Engineer",
          risk_level: "medium",
          diversity_score: 0.72,
          candidate_count: 15
        },
        {
          job_title: "Full Stack Developer",
          risk_level: "high",
          diversity_score: 0.65,
          candidate_count: 23
        },
        {
          job_title: "Backend Engineer",
          risk_level: "low",
          diversity_score: 0.78,
          candidate_count: 18
        },
        {
          job_title: "Frontend Developer",
          risk_level: "medium",
          diversity_score: 0.70,
          candidate_count: 12
        }
      ]
      
      setStats(mockStats)
      setBiasAlerts(mockBiasAlerts)
      setRiskHeatmapData(mockRiskData)
      setLastUpdated(new Date())
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const handleOverrideBias = async (alertId: string) => {
    // Handle bias override logic
    console.log("Overriding bias alert:", alertId)
    // In real implementation, this would call the API
  }

  const genderData = [
    { name: "Male", value: 60, color: "#0088FE" },
    { name: "Female", value: 35, color: "#00C49F" },
    { name: "Non-binary", value: 5, color: "#FFBB28" }
  ]

  const experienceData = [
    { level: "Junior", count: 8, percentage: 30 },
    { level: "Mid", count: 12, percentage: 45 },
    { level: "Senior", count: 7, percentage: 25 }
  ]

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="flex items-center space-x-2">
          <RefreshCw className="h-6 w-6 animate-spin" />
          <span>Loading dashboard...</span>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Dashboard</h1>
          <p className="text-muted-foreground">
            AI-powered hiring insights and bias monitoring
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <Button variant="outline" size="sm" onClick={fetchDashboardData}>
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </Button>
          <span className="text-sm text-muted-foreground">
            Last updated: {lastUpdated.toLocaleTimeString()}
          </span>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <StatsCard
          title="Total Candidates"
          value={stats?.total_candidates || 0}
          description="Active in pipeline"
          icon={Users}
          trend={{ value: 12, label: "from last month", isPositive: true }}
        />
        <StatsCard
          title="Active Jobs"
          value={stats?.total_jobs || 0}
          description="Currently hiring"
          icon={Briefcase}
          trend={{ value: 8, label: "from last month", isPositive: true }}
        />
        <StatsCard
          title="Avg Diversity Score"
          value={`${((stats?.avg_diversity_score || 0) * 100).toFixed(0)}%`}
          description="Across all positions"
          icon={TrendingUp}
          trend={{ value: 5, label: "from last month", isPositive: true }}
          badge={{ text: "Good", variant: "default" }}
        />
        <StatsCard
          title="High Risk Jobs"
          value={stats?.high_risk_jobs || 0}
          description="Need attention"
          icon={AlertTriangle}
          badge={{ text: "Monitor", variant: "destructive" }}
        />
      </div>

      {/* Alerts and Quick Actions */}
      {biasAlerts.length > 0 && (
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            <strong>{biasAlerts.length} bias alerts</strong> detected in recent actions. 
            Review and take action to maintain fair hiring practices.
          </AlertDescription>
        </Alert>
      )}

      {/* Main Content Grid */}
      <div className="grid gap-6 md:grid-cols-2">
        {/* Diversity Charts */}
        <div className="md:col-span-2">
          <DiversityChart
            genderData={genderData}
            experienceData={experienceData}
            diversityScore={stats?.avg_diversity_score || 0.72}
            riskLevel="medium"
          />
        </div>

        {/* Risk Heatmap */}
        <div className="md:col-span-1">
          <RiskHeatmap data={riskHeatmapData} />
        </div>

        {/* Bias Alerts */}
        <div className="md:col-span-1">
          <BiasAlerts alerts={biasAlerts} onOverride={handleOverrideBias} />
        </div>
      </div>

      {/* Recent Activity and Quick Actions */}
      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Activity className="h-5 w-5" />
              <span>Recent Activity</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                <div className="flex-1">
                  <p className="text-sm font-medium">New candidate uploaded</p>
                  <p className="text-xs text-muted-foreground">2 minutes ago</p>
                </div>
              </div>
              <div className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                <div className="flex-1">
                  <p className="text-sm font-medium">Scoring completed for 5 candidates</p>
                  <p className="text-xs text-muted-foreground">15 minutes ago</p>
                </div>
              </div>
              <div className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-yellow-500 rounded-full"></div>
                <div className="flex-1">
                  <p className="text-sm font-medium">Bias flag raised for Senior ML Engineer</p>
                  <p className="text-xs text-muted-foreground">1 hour ago</p>
                </div>
              </div>
              <div className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                <div className="flex-1">
                  <p className="text-sm font-medium">Action plan generated for Backend Engineer</p>
                  <p className="text-xs text-muted-foreground">2 hours ago</p>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Target className="h-5 w-5" />
              <span>Quick Actions</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <Button className="w-full justify-start" variant="outline">
                <Users className="h-4 w-4 mr-2" />
                Upload New Resumes
                <ArrowRight className="h-4 w-4 ml-auto" />
              </Button>
              <Button className="w-full justify-start" variant="outline">
                <Target className="h-4 w-4 mr-2" />
                Generate Action Plan
                <ArrowRight className="h-4 w-4 ml-auto" />
              </Button>
              <Button className="w-full justify-start" variant="outline">
                <TrendingUp className="h-4 w-4 mr-2" />
                View Analytics
                <ArrowRight className="h-4 w-4 ml-auto" />
              </Button>
              <Button className="w-full justify-start" variant="outline">
                <CheckCircle className="h-4 w-4 mr-2" />
                Review Bias Alerts
                <ArrowRight className="h-4 w-4 ml-auto" />
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* System Status */}
      <Card>
        <CardHeader>
          <CardTitle>System Status</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-3">
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              <span className="text-sm">AI Scoring Engine</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              <span className="text-sm">Bias Detection</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              <span className="text-sm">Database Connection</span>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
