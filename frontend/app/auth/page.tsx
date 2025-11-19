"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { motion } from "framer-motion"
import { FaMicrosoft } from "react-icons/fa"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { apiClient } from "@/lib/api-client"

export default function AuthPage() {
  const router = useRouter()
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState("")
  const [checkingConfig, setCheckingConfig] = useState(true)

  useEffect(() => {
    // Check if OAuth is configured
    const checkConfig = async () => {
      try {
        const response = await fetch("http://localhost:8000/api/config/status")
        if (response.ok) {
          const data = await response.json()
          if (!data.configured) {
            // Redirect to setup page
            router.push("/setup")
            return
          }
        }

        // Only check for existing token after we know config is set up
        if (typeof window !== "undefined") {
          const token = localStorage.getItem("outlook_access_token")
          if (token) {
            // Validate token by making a test request
            try {
              apiClient.setAccessToken(token)
              await apiClient.getDashboardSummary()
              // Token is valid, redirect to dashboard
              router.push("/dashboard")
            } catch (err) {
              // Token is invalid, clear it and stay on auth page
              localStorage.removeItem("outlook_access_token")
              localStorage.removeItem("outlook_refresh_token")
            }
          }
        }
      } catch (err) {
        console.error("Failed to check config:", err)
      } finally {
        setCheckingConfig(false)
      }
    }

    checkConfig()
  }, [router])

  if (checkingConfig) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-neon-cyan border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="mt-4 text-white/60">Checking configuration...</p>
        </div>
      </div>
    )
  }

  const handleLogin = async () => {
    setIsLoading(true)
    setError("")

    try {
      const { auth_url } = await apiClient.getLoginUrl()
      window.location.href = auth_url
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to initiate login")
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4 relative overflow-hidden">
      {/* Background effects */}
      <div className="absolute inset-0 -z-10">
        <div className="absolute top-20 left-20 w-96 h-96 bg-neon-cyan/20 rounded-full blur-3xl animate-float" />
        <div className="absolute bottom-20 right-20 w-96 h-96 bg-neon-purple/20 rounded-full blur-3xl animate-float" style={{ animationDelay: "1s" }} />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="w-full max-w-md"
      >
        <Card>
          <CardHeader className="text-center">
            <motion.h1
              className="text-4xl font-bold gradient-text mb-2"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.2 }}
            >
              Personal Agent
            </motion.h1>
            <CardTitle className="text-xl">Welcome Back</CardTitle>
            <CardDescription>
              Sign in with your Microsoft account to access your personal dashboard
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {error && (
              <div className="p-3 rounded-lg bg-red-500/20 border border-red-500/50 text-red-200 text-sm">
                {error}
              </div>
            )}

            <Button
              onClick={handleLogin}
              disabled={isLoading}
              className="w-full h-12 text-lg"
              size="lg"
            >
              <FaMicrosoft className="mr-2 h-5 w-5" />
              {isLoading ? "Redirecting..." : "Sign in with Microsoft"}
            </Button>

            <p className="text-xs text-center text-white/40 mt-4">
              By signing in, you agree to connect your Outlook calendar and email
            </p>
          </CardContent>
        </Card>

        <motion.p
          className="text-center text-white/60 mt-6 text-sm"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
        >
          Your intelligent daily assistant
        </motion.p>
      </motion.div>
    </div>
  )
}
