"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { motion } from "framer-motion"
import { apiClient } from "@/lib/api-client"
import { getAccessToken } from "@/lib/auth"
import DashboardHeader from "@/components/dashboard/DashboardHeader"
import SummaryCard from "@/components/dashboard/SummaryCard"
import CalendarWidget from "@/components/dashboard/CalendarWidget"
import EmailsWidget from "@/components/dashboard/EmailsWidget"
import TimeEntryWidget from "@/components/dashboard/TimeEntryWidget"

interface DashboardData {
  summary: {
    greeting: string
    date: string
    events_count: number
    emails_count: number
    tasks_count: number
  } | null
  events: any[]
  emails: any[]
  timeEntries: any | null
}

export default function DashboardPage() {
  const router = useRouter()
  const [isLoading, setIsLoading] = useState(true)
  const [data, setData] = useState<DashboardData>({
    summary: null,
    events: [],
    emails: [],
    timeEntries: null,
  })

  useEffect(() => {
    const token = getAccessToken()
    if (!token) {
      router.push("/auth")
      return
    }

    apiClient.setAccessToken(token)
    loadDashboardData()

    // Refresh data every 5 minutes
    const interval = setInterval(loadDashboardData, 5 * 60 * 1000)
    return () => clearInterval(interval)
  }, [router])

  const loadDashboardData = async () => {
    try {
      const [summary, events, emails, timeEntries] = await Promise.all([
        apiClient.getDashboardSummary(),
        apiClient.getTodaysEvents(),
        apiClient.getEmailsRequiringResponse(),
        apiClient.getPluginData("time-entry-suggestions").catch(() => null),
      ])

      setData({ summary, events, emails, timeEntries })
    } catch (error) {
      console.error("Failed to load dashboard data:", error)
      // If authentication fails, clear tokens and redirect to login
      if (error instanceof Error &&
          (error.message.includes("Authentication") ||
           error.message.includes("401") ||
           error.message.includes("Unauthorized"))) {
        // Clear tokens
        localStorage.removeItem("outlook_access_token")
        localStorage.removeItem("outlook_refresh_token")
        // Redirect to auth
        router.push("/auth")
      }
    } finally {
      setIsLoading(false)
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
          className="w-16 h-16 border-4 border-neon-cyan border-t-transparent rounded-full"
        />
      </div>
    )
  }

  return (
    <div className="min-h-screen p-6 relative overflow-hidden">
      {/* Background effects */}
      <div className="absolute inset-0 -z-10">
        <div className="absolute top-0 left-0 w-96 h-96 bg-neon-cyan/10 rounded-full blur-3xl" />
        <div className="absolute bottom-0 right-0 w-96 h-96 bg-neon-purple/10 rounded-full blur-3xl" />
      </div>

      <div className="max-w-7xl mx-auto space-y-6">
        <DashboardHeader onRefresh={loadDashboardData} />

        {data.summary && <SummaryCard summary={data.summary} />}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <CalendarWidget events={data.events} />
          <EmailsWidget
            emails={data.emails}
            onRefresh={async () => {
              const emails = await apiClient.getEmailsRequiringResponse()
              setData(prev => ({ ...prev, emails }))
            }}
          />
        </div>

        <div className="grid grid-cols-1 gap-6">
          <TimeEntryWidget
            data={data.timeEntries}
            onRefresh={async () => {
              const timeEntries = await apiClient.getPluginData("time-entry-suggestions", true).catch(() => null)
              setData(prev => ({ ...prev, timeEntries }))
            }}
          />
        </div>
      </div>
    </div>
  )
}
