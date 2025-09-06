"use client"

import React from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from "recharts"

interface DiversityChartProps {
  genderData: {
    name: string
    value: number
    color: string
  }[]
  experienceData: {
    level: string
    count: number
    percentage: number
  }[]
  diversityScore: number
  riskLevel: "low" | "medium" | "high"
}

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042']

export function DiversityChart({ genderData, experienceData, diversityScore, riskLevel }: DiversityChartProps) {
  const getRiskColor = (level: string) => {
    switch (level) {
      case "low": return "text-green-600"
      case "medium": return "text-yellow-600"
      case "high": return "text-red-600"
      default: return "text-gray-600"
    }
  }

  return (
    <div className="grid gap-4 md:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle>Gender Distribution</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={genderData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {genderData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Experience Distribution</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={experienceData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="level" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#8884d8" />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <Card className="md:col-span-2">
        <CardHeader>
          <CardTitle>Diversity Metrics</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <div>
              <div className="text-2xl font-bold">{diversityScore.toFixed(2)}</div>
              <p className="text-sm text-muted-foreground">Overall Diversity Score</p>
            </div>
            <div className="text-right">
              <div className={`text-lg font-semibold ${getRiskColor(riskLevel)}`}>
                {riskLevel.toUpperCase()} RISK
              </div>
              <p className="text-sm text-muted-foreground">Bias Risk Level</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
