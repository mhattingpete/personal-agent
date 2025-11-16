"use client"

import { useEffect, useState, Suspense } from "react"
import { useRouter, useSearchParams } from "next/navigation"
import { motion } from "framer-motion"
import { apiClient } from "@/lib/api-client"
import { setTokens } from "@/lib/auth"

function AuthCallbackContent() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const [status, setStatus] = useState("Processing...")
  const [error, setError] = useState("")

  useEffect(() => {
    const handleCallback = async () => {
      const code = searchParams.get("code")
      const errorParam = searchParams.get("error")

      if (errorParam) {
        setError(`Authentication failed: ${searchParams.get("error_description") || errorParam}`)
        setStatus("Error")
        return
      }

      if (!code) {
        setError("No authorization code received")
        setStatus("Error")
        return
      }

      try {
        setStatus("Exchanging authorization code...")
        const { access_token, refresh_token } = await apiClient.exchangeCodeForToken(code)

        setStatus("Saving credentials...")
        setTokens(access_token, refresh_token)
        apiClient.setAccessToken(access_token)

        setStatus("Redirecting to dashboard...")
        setTimeout(() => {
          router.push("/dashboard")
        }, 500)
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to complete authentication")
        setStatus("Error")
      }
    }

    handleCallback()
  }, [searchParams, router])

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        className="text-center"
      >
        {error ? (
          <div className="space-y-4">
            <div className="text-6xl">❌</div>
            <h1 className="text-2xl font-bold text-red-400">{status}</h1>
            <p className="text-white/60 max-w-md">{error}</p>
            <button
              onClick={() => router.push("/auth")}
              className="neon-button mt-4"
            >
              Try Again
            </button>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="flex items-center justify-center">
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
                className="w-16 h-16 border-4 border-neon-cyan border-t-transparent rounded-full"
              />
            </div>
            <h1 className="text-2xl font-bold gradient-text">{status}</h1>
            <p className="text-white/60">Please wait while we set up your account...</p>
          </div>
        )}
      </motion.div>
    </div>
  )
}

export default function AuthCallbackPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-neon-cyan border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="mt-4 text-white/60">Loading...</p>
        </div>
      </div>
    }>
      <AuthCallbackContent />
    </Suspense>
  )
}
