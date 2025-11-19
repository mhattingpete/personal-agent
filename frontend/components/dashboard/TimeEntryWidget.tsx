"use client"

import { useState } from "react"
import { motion } from "framer-motion"
import { HiClock, HiCalendar, HiDownload, HiRefresh } from "react-icons/hi"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { apiClient } from "@/lib/api-client"

interface TimeEntrySuggestion {
  project_name: string
  suggested_hours: number
  meeting_hours: number
  allocation_percent: number
}

interface TimeEntrySummary {
  total_work_hours: number
  meeting_hours: number
  available_hours: number
  filtered_meeting_count?: number
  excluded_meeting_count?: number
}

interface TimeEntryData {
  suggestions: TimeEntrySuggestion[]
  summary: TimeEntrySummary
  date: string
  last_updated: string
  cached?: boolean
  error?: string
}

interface TimeEntryWidgetProps {
  data?: TimeEntryData
  onRefresh?: () => Promise<void>
}

export default function TimeEntryWidget({ data, onRefresh }: TimeEntryWidgetProps) {
  const [isExporting, setIsExporting] = useState(false)
  const [isRefreshing, setIsRefreshing] = useState(false)

  const handleExport = async () => {
    if (!data?.suggestions || data.suggestions.length === 0) return

    setIsExporting(true)
    try {
      // Create CSV content
      const csvContent = [
        ["Date", "Project", "Hours", "Notes"],
        ...data.suggestions.map((s) => [
          data.date,
          s.project_name,
          s.suggested_hours.toFixed(2),
          `Auto-suggested (meetings: ${s.meeting_hours}h)`,
        ]),
      ]
        .map((row) => row.join(","))
        .join("\\n")

      // Download CSV
      const blob = new Blob([csvContent], { type: "text/csv" })
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement("a")
      a.href = url
      a.download = `time-entries-${data.date}.csv`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error("Failed to export:", error)
    } finally {
      setIsExporting(false)
    }
  }

  const handleRefresh = async () => {
    if (!onRefresh) return

    setIsRefreshing(true)
    try {
      await onRefresh()
    } catch (error) {
      console.error("Failed to refresh:", error)
    } finally {
      setIsRefreshing(false)
    }
  }

  const formatHours = (hours: number) => {
    return `${hours.toFixed(1)}h`
  }

  const getProgressColor = (hours: number, total: number) => {
    const percentage = (hours / total) * 100
    if (percentage < 30) return "bg-red-400"
    if (percentage < 60) return "bg-yellow-400"
    return "bg-green-400"
  }

  if (data?.error) {
    return (
      <motion.div
        initial={{ opacity: 0, x: 20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ delay: 0.3 }}
      >
        <Card className="border-neon-cyan/30 h-full">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <HiClock className="h-5 w-5 text-neon-cyan" />
              Time Entry Suggestions
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-center py-8">
              <p className="text-red-400">Error: {data.error}</p>
              <button
                onClick={handleRefresh}
                className="mt-4 px-4 py-2 bg-neon-cyan/20 text-neon-cyan border border-neon-cyan/30 rounded-lg hover:bg-neon-cyan/30 transition-colors"
              >
                Retry
              </button>
            </div>
          </CardContent>
        </Card>
      </motion.div>
    )
  }

  if (!data) {
    return (
      <motion.div
        initial={{ opacity: 0, x: 20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ delay: 0.3 }}
      >
        <Card className="border-neon-cyan/30 h-full">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <HiClock className="h-5 w-5 text-neon-cyan" />
              Time Entry Suggestions
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-white/40 text-center py-8">Loading...</p>
          </CardContent>
        </Card>
      </motion.div>
    )
  }

  return (
    <motion.div
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: 0.3 }}
    >
      <Card className="border-neon-cyan/30 h-full">
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <HiClock className="h-5 w-5 text-neon-cyan" />
              Today's Time Entry Suggestions
            </CardTitle>
            <div className="flex items-center gap-2">
              {data.cached && (
                <span
                  className="text-xs px-2 py-1 rounded-full bg-neon-purple/20 text-neon-purple border border-neon-purple/30"
                  title="From cache"
                >
                  Cached
                </span>
              )}
              <button
                onClick={handleRefresh}
                disabled={isRefreshing}
                className="p-2 rounded hover:bg-white/10 transition-colors disabled:opacity-50"
                title="Refresh suggestions"
              >
                <HiRefresh
                  className={`h-4 w-4 text-neon-cyan ${
                    isRefreshing ? "animate-spin" : ""
                  }`}
                />
              </button>
              <button
                onClick={handleExport}
                disabled={isExporting || data.suggestions.length === 0}
                className="flex items-center gap-2 px-3 py-1 rounded bg-neon-cyan/20 text-neon-cyan border border-neon-cyan/30 hover:bg-neon-cyan/30 transition-colors disabled:opacity-50 disabled:cursor-not-allowed text-sm"
                title="Export to CSV"
              >
                <HiDownload className="h-4 w-4" />
                Export
              </button>
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* Summary */}
          <div className="p-4 rounded-lg bg-white/5 border border-white/10">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <HiCalendar className="h-4 w-4 text-neon-cyan" />
                <span className="text-sm text-white/60">{data.date}</span>
              </div>
              <span className="text-xs text-white/40">
                {new Date(data.last_updated).toLocaleTimeString()}
              </span>
            </div>

            <div className="grid grid-cols-3 gap-4 text-center">
              <div>
                <p className="text-xs text-white/60 mb-1">Total</p>
                <p className="text-lg font-semibold text-white">
                  {formatHours(data.summary.total_work_hours)}
                </p>
              </div>
              <div>
                <p className="text-xs text-white/60 mb-1">Meetings</p>
                <p className="text-lg font-semibold text-orange-400">
                  {formatHours(data.summary.meeting_hours)}
                </p>
              </div>
              <div>
                <p className="text-xs text-white/60 mb-1">Available</p>
                <p className="text-lg font-semibold text-green-400">
                  {formatHours(data.summary.available_hours)}
                </p>
              </div>
            </div>

            {(data.summary.filtered_meeting_count !== undefined ||
              data.summary.excluded_meeting_count !== undefined) && (
              <p className="text-xs text-white/40 mt-3 text-center">
                {data.summary.excluded_meeting_count} meetings excluded (stand-ups
                or ≤15min)
              </p>
            )}
          </div>

          {/* Suggestions */}
          <div className="space-y-2 max-h-64 overflow-y-auto">
            {data.suggestions.length === 0 ? (
              <p className="text-white/40 text-center py-4">
                No time entries to suggest for today
              </p>
            ) : (
              data.suggestions.map((suggestion, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 5 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 + index * 0.1 }}
                  className="p-3 rounded-lg bg-white/5 border border-white/10 hover:border-neon-cyan/50 transition-all"
                >
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="font-semibold text-white">
                      {suggestion.project_name}
                    </h4>
                    <span className="text-lg font-bold text-neon-cyan">
                      {formatHours(suggestion.suggested_hours)}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="flex-1 h-2 bg-white/10 rounded-full overflow-hidden">
                      <div
                        className={`h-full ${getProgressColor(
                          suggestion.suggested_hours,
                          data.summary.total_work_hours
                        )} transition-all`}
                        style={{
                          width: `${
                            (suggestion.suggested_hours /
                              data.summary.total_work_hours) *
                            100
                          }%`,
                        }}
                      />
                    </div>
                    <span className="text-xs text-white/40">
                      {Math.round(suggestion.allocation_percent * 100)}%
                    </span>
                  </div>
                </motion.div>
              ))
            )}
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}
