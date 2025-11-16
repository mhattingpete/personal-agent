"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

export default function Home() {
  const router = useRouter()
  const [checking, setChecking] = useState(true)

  useEffect(() => {
    const checkSetup = async () => {
      try {
        // First check if OAuth is configured
        const configRes = await fetch(`${API_URL}/api/config/status`)
        const configData = await configRes.json()

        if (!configData.configured) {
          // Not configured, go to setup
          router.push("/setup")
          return
        }

        // Check if user is authenticated
        const token = localStorage.getItem("outlook_access_token")
        if (token) {
          router.push("/dashboard")
        } else {
          router.push("/auth")
        }
      } catch (error) {
        console.error("Failed to check setup:", error)
        // On error, assume not configured and go to setup
        router.push("/setup")
      } finally {
        setChecking(false)
      }
    }

    checkSetup()
  }, [router])

  return (
    <div className="flex items-center justify-center min-h-screen">
      <div className="text-center">
        <h1 className="text-2xl gradient-text">Loading Personal Agent...</h1>
      </div>
    </div>
  )
}
