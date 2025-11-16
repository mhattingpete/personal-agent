"use client"

import { useState, useEffect } from "react"
import { useRouter } from "next/navigation"

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

export default function SetupPage() {
  const router = useRouter()
  const [clientId, setClientId] = useState("")
  const [clientSecret, setClientSecret] = useState("")
  const [tenantId, setTenantId] = useState("common")
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [success, setSuccess] = useState(false)
  const [checking, setChecking] = useState(true)

  useEffect(() => {
    // Check if already configured
    fetch(`${API_URL}/api/config/status`)
      .then((res) => res.json())
      .then((data) => {
        if (data.configured) {
          // Already configured, redirect to auth
          router.push("/auth")
        } else {
          setChecking(false)
          // Pre-fill if partially configured
          if (data.client_id) setClientId(data.client_id)
          if (data.tenant_id) setTenantId(data.tenant_id)
        }
      })
      .catch(() => {
        setChecking(false)
      })
  }, [router])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError("")
    setSuccess(false)

    try {
      const response = await fetch(`${API_URL}/api/config/save`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          client_id: clientId,
          client_secret: clientSecret,
          tenant_id: tenantId,
        }),
      })

      if (!response.ok) {
        throw new Error("Failed to save configuration")
      }

      setSuccess(true)
      setTimeout(() => {
        router.push("/auth")
      }, 1500)
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred")
    } finally {
      setLoading(false)
    }
  }

  if (checking) {
    return (
      <div className="min-h-screen bg-dark-bg flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl gradient-text">Checking configuration...</h1>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-dark-bg flex items-center justify-center p-4">
      <div className="max-w-2xl w-full">
        <div className="glass-card p-8">
          <h1 className="text-3xl font-bold gradient-text mb-2">
            Configure Microsoft OAuth
          </h1>
          <p className="text-gray-400 mb-6">
            Set up your Microsoft OAuth credentials to get started
          </p>

          <div className="bg-dark-elevated border border-neon-cyan/20 rounded-lg p-4 mb-6">
            <h2 className="text-sm font-semibold text-neon-cyan mb-2">
              📋 Setup Instructions
            </h2>
            <ol className="text-sm text-gray-300 space-y-1 list-decimal list-inside">
              <li>
                Go to{" "}
                <a
                  href="https://portal.azure.com/#blade/Microsoft_AAD_RegisteredApps/ApplicationsListBlade"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-neon-cyan hover:underline"
                >
                  Azure Portal
                </a>
              </li>
              <li>Click &quot;New registration&quot;</li>
              <li>Set name (e.g., &quot;Personal Agent&quot;)</li>
              <li>
                Set redirect URI: <code className="text-neon-purple">http://localhost:3000/auth/callback</code>
              </li>
              <li>Copy the Application (client) ID and Directory (tenant) ID</li>
              <li>Go to &quot;Certificates & secrets&quot; → Create new client secret</li>
              <li>Copy the secret value (only shown once!)</li>
              <li>Set API permissions: Mail.Read, Calendars.Read, User.Read</li>
            </ol>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label htmlFor="clientId" className="block text-sm font-medium text-gray-300 mb-1">
                Application (client) ID *
              </label>
              <input
                type="text"
                id="clientId"
                value={clientId}
                onChange={(e) => setClientId(e.target.value)}
                required
                className="w-full px-4 py-2 bg-dark-elevated border border-gray-700 rounded-lg focus:outline-none focus:border-neon-cyan text-white"
                placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
              />
            </div>

            <div>
              <label htmlFor="clientSecret" className="block text-sm font-medium text-gray-300 mb-1">
                Client Secret *
              </label>
              <input
                type="password"
                id="clientSecret"
                value={clientSecret}
                onChange={(e) => setClientSecret(e.target.value)}
                required
                className="w-full px-4 py-2 bg-dark-elevated border border-gray-700 rounded-lg focus:outline-none focus:border-neon-cyan text-white"
                placeholder="Enter your client secret"
              />
            </div>

            <div>
              <label htmlFor="tenantId" className="block text-sm font-medium text-gray-300 mb-1">
                Tenant ID
              </label>
              <input
                type="text"
                id="tenantId"
                value={tenantId}
                onChange={(e) => setTenantId(e.target.value)}
                className="w-full px-4 py-2 bg-dark-elevated border border-gray-700 rounded-lg focus:outline-none focus:border-neon-cyan text-white"
                placeholder="common (or your tenant ID)"
              />
              <p className="text-xs text-gray-500 mt-1">
                Use &quot;common&quot; for personal Microsoft accounts, or your specific tenant ID for organization accounts
              </p>
            </div>

            {error && (
              <div className="bg-red-500/10 border border-red-500/50 rounded-lg p-3 text-red-400 text-sm">
                {error}
              </div>
            )}

            {success && (
              <div className="bg-green-500/10 border border-green-500/50 rounded-lg p-3 text-green-400 text-sm">
                Configuration saved! Redirecting...
              </div>
            )}

            <button
              type="submit"
              disabled={loading || success}
              className="w-full px-6 py-3 bg-gradient-to-r from-neon-cyan to-neon-purple text-white font-semibold rounded-lg hover:opacity-90 transition disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? "Saving..." : success ? "Saved! Redirecting..." : "Save Configuration"}
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}
