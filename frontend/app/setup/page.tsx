"use client"

import { useState, useEffect } from "react"
import { useRouter } from "next/navigation"

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

export default function SetupPage() {
  const router = useRouter()
  const [clientId, setClientId] = useState("")
  const [clientSecret, setClientSecret] = useState("")
  const [tenantId, setTenantId] = useState("common")
  const [classificationProvider, setClassificationProvider] = useState("agent_sdk")
  const [anthropicApiKey, setAnthropicApiKey] = useState("")
  const [sharePointEnabled, setSharePointEnabled] = useState(false)
  const [sharePointUrl, setSharePointUrl] = useState("")
  const [localFilePath, setLocalFilePath] = useState("Innovation Weekly lookahaed.xlsx")
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [success, setSuccess] = useState(false)
  const [checking, setChecking] = useState(true)

  useEffect(() => {
    // Load existing configuration to pre-fill the form
    Promise.all([
      fetch(`${API_URL}/api/config/status`).then((res) => res.json()),
      fetch(`${API_URL}/api/config/classification`).then((res) => res.json()),
      fetch(`${API_URL}/api/config/sharepoint`).then((res) => res.json()),
    ])
      .then(([oauthData, classificationData, sharepointData]) => {
        setChecking(false)

        // Pre-fill OAuth settings if they exist
        if (oauthData.client_id) setClientId(oauthData.client_id)
        if (oauthData.tenant_id) setTenantId(oauthData.tenant_id)

        // Pre-fill classification settings if they exist
        if (classificationData.provider) setClassificationProvider(classificationData.provider)

        // Pre-fill SharePoint settings if they exist
        if (sharepointData.enabled) setSharePointEnabled(sharepointData.enabled)
        if (sharepointData.sharepoint_url) setSharePointUrl(sharepointData.sharepoint_url)
        if (sharepointData.local_file_path) setLocalFilePath(sharepointData.local_file_path)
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
      // Save OAuth config (only if credentials are provided)
      if (clientId && clientSecret) {
        const oauthResponse = await fetch(`${API_URL}/api/config/save`, {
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

        if (!oauthResponse.ok) {
          throw new Error("Failed to save OAuth configuration")
        }
      }

      // Save classification config (always save provider selection)
      const classificationResponse = await fetch(`${API_URL}/api/config/classification`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          provider: classificationProvider,
          anthropic_api_key: anthropicApiKey || "",
        }),
      })

      if (!classificationResponse.ok) {
        throw new Error("Failed to save classification configuration")
      }

      // Save SharePoint config
      const sharepointResponse = await fetch(`${API_URL}/api/config/sharepoint`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          enabled: sharePointEnabled,
          sharepoint_url: sharePointUrl || null,
          local_file_path: localFilePath || null,
        }),
      })

      if (!sharepointResponse.ok) {
        throw new Error("Failed to save SharePoint configuration")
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
              <li>Set API permissions: Mail.Read, Calendars.Read, User.Read, <strong>Files.Read</strong> (for SharePoint)</li>
            </ol>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label htmlFor="clientId" className="block text-sm font-medium text-gray-300 mb-1">
                Application (client) ID {!clientId && "(Optional - leave blank to only update classification)"}
              </label>
              <input
                type="text"
                id="clientId"
                value={clientId}
                onChange={(e) => setClientId(e.target.value)}
                className="w-full px-4 py-2 bg-dark-elevated border border-gray-700 rounded-lg focus:outline-none focus:border-neon-cyan text-white"
                placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
              />
            </div>

            <div>
              <label htmlFor="clientSecret" className="block text-sm font-medium text-gray-300 mb-1">
                Client Secret {!clientSecret && "(Optional - leave blank to only update classification)"}
              </label>
              <input
                type="password"
                id="clientSecret"
                value={clientSecret}
                onChange={(e) => setClientSecret(e.target.value)}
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

            {/* AI Email Classification Section */}
            <div className="border-t border-gray-700 pt-6">
              <h3 className="text-lg font-semibold text-neon-cyan mb-2">
                🤖 AI Email Classification
              </h3>
              <p className="text-sm text-gray-400 mb-4">
                Use Claude AI to intelligently classify which emails require your response.
                Agent SDK uses your Claude Code subscription (no API key needed).
              </p>

              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">
                    Classification Provider
                  </label>
                  <div className="space-y-2">
                    <label className="flex items-start p-3 bg-dark-elevated border border-gray-700 rounded-lg cursor-pointer hover:border-neon-cyan transition">
                      <input
                        type="radio"
                        name="provider"
                        value="agent_sdk"
                        checked={classificationProvider === "agent_sdk"}
                        onChange={(e) => setClassificationProvider(e.target.value)}
                        className="mt-1 mr-3"
                      />
                      <div>
                        <div className="font-medium text-white">Agent SDK ⭐ Recommended</div>
                        <div className="text-xs text-gray-400">
                          Uses your Claude Code subscription - no API key needed. Fast classification with Claude 4.5 Haiku.
                        </div>
                      </div>
                    </label>

                    <label className="flex items-start p-3 bg-dark-elevated border border-gray-700 rounded-lg cursor-pointer hover:border-neon-cyan transition">
                      <input
                        type="radio"
                        name="provider"
                        value="api"
                        checked={classificationProvider === "api"}
                        onChange={(e) => setClassificationProvider(e.target.value)}
                        className="mt-1 mr-3"
                      />
                      <div>
                        <div className="font-medium text-white">Direct API</div>
                        <div className="text-xs text-gray-400">
                          Standard Claude Messages API with structured outputs
                        </div>
                      </div>
                    </label>
                  </div>
                </div>

                <div>
                  <label htmlFor="anthropicApiKey" className="block text-sm font-medium text-gray-300 mb-1">
                    Anthropic API Key {classificationProvider === "agent_sdk" && "(Not needed for Agent SDK)"}
                  </label>
                  <input
                    type="password"
                    id="anthropicApiKey"
                    value={anthropicApiKey}
                    onChange={(e) => setAnthropicApiKey(e.target.value)}
                    className="w-full px-4 py-2 bg-dark-elevated border border-gray-700 rounded-lg focus:outline-none focus:border-neon-cyan text-white"
                    placeholder={classificationProvider === "agent_sdk" ? "Not required for Agent SDK" : "sk-ant-api03-..."}
                    disabled={classificationProvider === "agent_sdk"}
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    {classificationProvider === "agent_sdk"
                      ? "Agent SDK uses your Claude Code subscription - no API key required."
                      : <>Get your API key from{" "}
                        <a
                          href="https://console.anthropic.com/"
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-neon-cyan hover:underline"
                        >
                          console.anthropic.com
                        </a>
                      </>
                    }
                  </p>
                </div>
              </div>
            </div>

            {/* Time Entry Suggestions (SharePoint) Section */}
            <div className="border-t border-gray-700 pt-6">
              <h3 className="text-lg font-semibold text-neon-cyan mb-2">
                ⏰ Time Entry Suggestions
              </h3>
              <p className="text-sm text-gray-400 mb-4">
                Auto-suggest time entries based on calendar events and weekly Excel plan.
                Subtracts meeting time from your daily allocation (7.4h).
              </p>

              <div className="space-y-4">
                <label className="flex items-center p-3 bg-dark-elevated border border-gray-700 rounded-lg cursor-pointer hover:border-neon-cyan transition">
                  <input
                    type="checkbox"
                    checked={sharePointEnabled}
                    onChange={(e) => setSharePointEnabled(e.target.checked)}
                    className="mr-3"
                  />
                  <div>
                    <div className="font-medium text-white">Enable Time Entry Suggestions</div>
                    <div className="text-xs text-gray-400">
                      Show suggested time entries on dashboard based on your weekly plan
                    </div>
                  </div>
                </label>

                {sharePointEnabled && (
                  <div className="space-y-4 pl-4 border-l-2 border-neon-cyan/30">
                    <div className="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-3 text-xs text-yellow-200">
                      <p className="font-semibold mb-1">⚠️ SharePoint Requires Files.Read Scope</p>
                      <p>Make sure you added <strong>Files.Read</strong> permission in Azure (step 8 above) before using SharePoint URLs.</p>
                    </div>

                    <div>
                      <label htmlFor="sharepointUrl" className="block text-sm font-medium text-gray-300 mb-1">
                        SharePoint File URL (Optional for production)
                      </label>
                      <input
                        type="text"
                        id="sharepointUrl"
                        value={sharePointUrl}
                        onChange={(e) => setSharePointUrl(e.target.value)}
                        className="w-full px-4 py-2 bg-dark-elevated border border-gray-700 rounded-lg focus:outline-none focus:border-neon-cyan text-white text-sm"
                        placeholder="https://yourcompany.sharepoint.com/..."
                      />
                      <p className="text-xs text-gray-500 mt-1">
                        Full SharePoint URL to your weekly lookahead Excel file
                      </p>
                    </div>

                    <div>
                      <label htmlFor="localFilePath" className="block text-sm font-medium text-gray-300 mb-1">
                        Local File Path (For testing)
                      </label>
                      <input
                        type="text"
                        id="localFilePath"
                        value={localFilePath}
                        onChange={(e) => setLocalFilePath(e.target.value)}
                        className="w-full px-4 py-2 bg-dark-elevated border border-gray-700 rounded-lg focus:outline-none focus:border-neon-cyan text-white text-sm"
                        placeholder="Innovation Weekly lookahaed.xlsx"
                      />
                      <p className="text-xs text-gray-500 mt-1">
                        Path to local Excel file for testing (relative to project root)
                      </p>
                    </div>

                    <div className="bg-neon-purple/10 border border-neon-purple/30 rounded-lg p-3 text-xs text-gray-300">
                      <p className="font-semibold text-neon-purple mb-1">💡 How it works:</p>
                      <ul className="list-disc list-inside space-y-1">
                        <li>Starts with 7.4h workday allocation</li>
                        <li>Subtracts meeting time (excluding stand-ups and meetings ≤15min)</li>
                        <li>Distributes remaining time based on your Excel project allocations</li>
                        <li>Caches suggestions for 7 days for performance</li>
                      </ul>
                    </div>
                  </div>
                )}
              </div>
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
