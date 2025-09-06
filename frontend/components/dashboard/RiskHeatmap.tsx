"use client"

import React from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { AlertTriangle, CheckCircle, XCircle } from "lucide-react"

interface RiskHeatmapData {
  job_title: string
  risk_level: "low" | "medium" | "high"
  diversity_score: number
  candidate_count: number
}

interface RiskHeatmapProps {
  data: RiskHeatmapData[]
}

export function RiskHeatmap({ data }: RiskHeatmapProps) {
  const getRiskIcon = (level: string) => {
    switch (level) {
      case "low": return <CheckCircle className="h-4 w-4 text-green-600" />
      case "medium": return <AlertTriangle className="h-4 w-4 text-yellow-600" />
      case "high": return <XCircle className="h-4 w-4 text-red-600" />
      default: return <AlertTriangle className="h-4 w-4 text-gray-600" />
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

  const getScoreColor = (score: number) => {
    if (score >= 0.8) return "text-green-600"
    if (score >= 0.6) return "text-yellow-600"
    return "text-red-600"
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Risk Heatmap by Job</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {data.map((job, index) => (
            <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
              <div className="flex items-center space-x-4">
                {getRiskIcon(job.risk_level)}
                <div>
                  <h4 className="font-medium">{job.job_title}</h4>
                  <p className="text-sm text-muted-foreground">
                    {job.candidate_count} candidates
                  </p>
                </div>
              </div>
              <div className="flex items-center space-x-4">
                <div className="text-right">
                  <div className={`font-semibold ${getScoreColor(job.diversity_score)}`}>
                    {(job.diversity_score * 100).toFixed(0)}%
                  </div>
                  <p className="text-xs text-muted-foreground">Diversity Score</p>
                </div>
                <Badge variant={getRiskBadgeVariant(job.risk_level)}>
                  {job.risk_level.toUpperCase()}
                </Badge>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
