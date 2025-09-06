"use client"

import React from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { AlertTriangle, Clock, User, FileText, CheckCircle } from "lucide-react"

interface BiasAlert {
  id: string
  action: string
  reason: string
  created_at: string
  severity: "high" | "medium" | "low"
}

interface BiasAlertsProps {
  alerts: BiasAlert[]
  onOverride?: (alertId: string) => void
}

export function BiasAlerts({ alerts, onOverride }: BiasAlertsProps) {
  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case "high": return <AlertTriangle className="h-4 w-4 text-red-600" />
      case "medium": return <AlertTriangle className="h-4 w-4 text-yellow-600" />
      case "low": return <AlertTriangle className="h-4 w-4 text-blue-600" />
      default: return <AlertTriangle className="h-4 w-4 text-gray-600" />
    }
  }

  const getSeverityBadgeVariant = (severity: string) => {
    switch (severity) {
      case "high": return "destructive" as const
      case "medium": return "secondary" as const
      case "low": return "default" as const
      default: return "outline" as const
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <AlertTriangle className="h-5 w-5" />
          <span>Bias Alerts</span>
          <Badge variant="destructive">{alerts.length}</Badge>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {alerts.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              <CheckCircle className="h-12 w-12 mx-auto mb-4 text-green-600" />
              <p>No bias alerts detected</p>
              <p className="text-sm">All recent actions appear to be unbiased</p>
            </div>
          ) : (
            alerts.map((alert) => (
              <div key={alert.id} className="flex items-start space-x-4 p-4 border rounded-lg">
                <div className="flex-shrink-0">
                  {getSeverityIcon(alert.severity)}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center space-x-2 mb-2">
                    <Badge variant={getSeverityBadgeVariant(alert.severity)}>
                      {alert.severity.toUpperCase()}
                    </Badge>
                    <span className="text-sm text-muted-foreground">
                      {formatDate(alert.created_at)}
                    </span>
                  </div>
                  <h4 className="font-medium mb-1">
                    {alert.action.replace('_', ' ').toUpperCase()}
                  </h4>
                  {alert.reason && (
                    <p className="text-sm text-muted-foreground mb-3">
                      {alert.reason}
                    </p>
                  )}
                  {alert.severity === "high" && onOverride && (
                    <Button 
                      variant="outline" 
                      size="sm"
                      onClick={() => onOverride(alert.id)}
                    >
                      Review & Override
                    </Button>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </CardContent>
    </Card>
  )
}
