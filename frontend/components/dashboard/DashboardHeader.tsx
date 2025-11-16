"use client"

import { motion } from "framer-motion"
import { HiRefresh, HiLogout, HiCog } from "react-icons/hi"
import { Button } from "@/components/ui/button"
import { useRouter } from "next/navigation"
import { clearTokens } from "@/lib/auth"

interface DashboardHeaderProps {
  onRefresh: () => void
}

export default function DashboardHeader({ onRefresh }: DashboardHeaderProps) {
  const router = useRouter()

  const handleLogout = () => {
    clearTokens()
    router.push("/auth")
  }

  const handleSettings = () => {
    router.push("/setup")
  }

  return (
    <motion.header
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex items-center justify-between"
    >
      <div>
        <h1 className="text-4xl font-bold gradient-text">Personal Agent</h1>
        <p className="text-white/60 mt-1">Your intelligent daily dashboard</p>
      </div>

      <div className="flex items-center gap-3">
        <Button variant="outline" size="icon" onClick={onRefresh} title="Refresh">
          <HiRefresh className="h-5 w-5" />
        </Button>
        <Button variant="outline" size="icon" onClick={handleSettings} title="Settings">
          <HiCog className="h-5 w-5" />
        </Button>
        <Button variant="outline" size="icon" onClick={handleLogout} title="Logout">
          <HiLogout className="h-5 w-5" />
        </Button>
      </div>
    </motion.header>
  )
}
