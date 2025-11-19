"use client"

import { useState, useEffect } from "react"
import { motion } from "framer-motion"
import { HiMail, HiPaperClip, HiExclamation, HiLightningBolt, HiInformationCircle, HiRefresh } from "react-icons/hi"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { apiClient } from "@/lib/api-client"

interface Email {
  id: string
  subject: string
  from_email: string
  from_name: string
  received_time: string
  preview: string
  is_read: boolean
  has_attachments: boolean
  importance: string
  ai_classification?: {
    requires_response: boolean
    confidence: number
    reasoning: string
    provider: string
    model_version: string
  }
}

interface EmailsWidgetProps {
  emails: Email[]
  onRefresh?: () => Promise<void>
}

export default function EmailsWidget({ emails, onRefresh }: EmailsWidgetProps) {
  const [providerInfo, setProviderInfo] = useState<{ provider: string; message: string } | null>(null)
  const [rerunningIds, setRerunningIds] = useState<Set<string>>(new Set())

  useEffect(() => {
    // Fetch classification provider info
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
    fetch(`${apiUrl}/api/config/classification`)
      .then((res) => res.json())
      .then((data) => {
        setProviderInfo({
          provider: data.provider,
          message: data.message,
        })
      })
      .catch(() => {
        // Ignore errors, provider badge just won't show
      })
  }, [])

  const formatTime = (dateString: string) => {
    const date = new Date(dateString)
    const now = new Date()
    const diffMs = now.getTime() - date.getTime()
    const diffMins = Math.floor(diffMs / 60000)
    const diffHours = Math.floor(diffMins / 60)
    const diffDays = Math.floor(diffHours / 24)

    if (diffMins < 60) return `${diffMins}m ago`
    if (diffHours < 24) return `${diffHours}h ago`
    if (diffDays < 7) return `${diffDays}d ago`
    return date.toLocaleDateString()
  }

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return "text-green-400"
    if (confidence >= 0.6) return "text-yellow-400"
    return "text-orange-400"
  }

  const getConfidenceLabel = (confidence: number) => {
    if (confidence >= 0.8) return "High"
    if (confidence >= 0.6) return "Medium"
    return "Low"
  }

  const handleRerunClassification = async (emailId: string) => {
    setRerunningIds(prev => new Set(prev).add(emailId))
    try {
      await apiClient.deleteEmailClassification(emailId)
      // Refresh the emails list to get new classification
      if (onRefresh) {
        await onRefresh()
      }
    } catch (error) {
      console.error("Failed to rerun classification:", error)
    } finally {
      setRerunningIds(prev => {
        const next = new Set(prev)
        next.delete(emailId)
        return next
      })
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: 0.2 }}
    >
      <Card className="border-neon-purple/30 h-full">
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <HiMail className="h-5 w-5 text-neon-purple" />
              Emails Requiring Response
            </CardTitle>
            {providerInfo && (
              <div className="flex items-center gap-2">
                <HiLightningBolt className="h-4 w-4 text-neon-cyan" />
                <span
                  className={`text-xs px-2 py-1 rounded-full ${
                    providerInfo.provider === "agent_sdk"
                      ? "bg-neon-purple/20 text-neon-purple border border-neon-purple/30"
                      : "bg-neon-cyan/20 text-neon-cyan border border-neon-cyan/30"
                  }`}
                  title={providerInfo.message}
                >
                  {providerInfo.provider === "agent_sdk" ? "Agent SDK" : "API"}
                </span>
              </div>
            )}
          </div>
        </CardHeader>
        <CardContent className="space-y-3 max-h-96 overflow-y-auto">
          {emails.length === 0 ? (
            <p className="text-white/40 text-center py-8">
              All caught up! No emails requiring response
            </p>
          ) : (
            emails.map((email, index) => (
              <motion.div
                key={email.id}
                initial={{ opacity: 0, x: 10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.3 + index * 0.1 }}
                className="p-4 rounded-lg bg-white/5 border border-white/10 hover:border-neon-purple/50 transition-all cursor-pointer"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <h4 className="font-semibold text-white truncate">{email.subject}</h4>
                      {email.importance === "high" && (
                        <HiExclamation className="h-4 w-4 text-red-400 flex-shrink-0" />
                      )}
                      {email.has_attachments && (
                        <HiPaperClip className="h-4 w-4 text-white/40 flex-shrink-0" />
                      )}
                    </div>
                    <p className="text-sm text-white/60 mt-1">
                      From: {email.from_name}
                    </p>
                    <p className="text-sm text-white/40 mt-2 line-clamp-2">
                      {email.preview}
                    </p>
                    {email.ai_classification && (
                      <div className="flex items-center gap-2 mt-2">
                        <div className="flex items-center gap-1">
                          <span className="text-xs text-white/50">AI Confidence:</span>
                          <span
                            className={`text-xs font-semibold ${getConfidenceColor(
                              email.ai_classification.confidence
                            )}`}
                          >
                            {getConfidenceLabel(email.ai_classification.confidence)} (
                            {Math.round(email.ai_classification.confidence * 100)}%)
                          </span>
                        </div>
                        <div className="group relative">
                          <HiInformationCircle className="h-4 w-4 text-white/40 hover:text-neon-cyan cursor-help" />
                          <div className="absolute left-0 bottom-full mb-2 hidden group-hover:block w-64 p-2 bg-dark-elevated border border-neon-cyan/30 rounded-lg text-xs text-white/80 z-10">
                            <p className="font-semibold text-neon-cyan mb-1">AI Reasoning:</p>
                            <p>{email.ai_classification.reasoning}</p>
                          </div>
                        </div>
                        <button
                          onClick={(e) => {
                            e.stopPropagation()
                            handleRerunClassification(email.id)
                          }}
                          disabled={rerunningIds.has(email.id)}
                          className="ml-auto p-1 rounded hover:bg-white/10 transition-colors disabled:opacity-50 disabled:cursor-not-allowed group/rerun"
                          title="Rerun classification"
                        >
                          <HiRefresh
                            className={`h-4 w-4 text-white/40 group-hover/rerun:text-neon-purple transition-colors ${
                              rerunningIds.has(email.id) ? "animate-spin" : ""
                            }`}
                          />
                        </button>
                      </div>
                    )}
                  </div>
                  <span className="text-xs text-white/40 flex-shrink-0 ml-2">
                    {formatTime(email.received_time)}
                  </span>
                </div>
              </motion.div>
            ))
          )}
        </CardContent>
      </Card>
    </motion.div>
  )
}
