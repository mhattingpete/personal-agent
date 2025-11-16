"use client"

import { motion } from "framer-motion"
import { HiCalendar, HiMail, HiCheckCircle } from "react-icons/hi"
import { Card, CardContent } from "@/components/ui/card"

interface SummaryCardProps {
  summary: {
    greeting: string
    date: string
    events_count: number
    emails_count: number
    tasks_count: number
  }
}

export default function SummaryCard({ summary }: SummaryCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.1 }}
    >
      <Card className="border-neon-cyan/30">
        <CardContent className="p-8">
          <div className="space-y-4">
            <div>
              <h2 className="text-3xl font-bold glow-text text-neon-cyan">
                {summary.greeting}
              </h2>
              <p className="text-white/60 text-lg mt-1">{summary.date}</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-4">
              <div className="flex items-center gap-4">
                <div className="p-3 rounded-lg bg-neon-cyan/20 border border-neon-cyan/50">
                  <HiCalendar className="h-6 w-6 text-neon-cyan" />
                </div>
                <div>
                  <p className="text-2xl font-bold">{summary.events_count}</p>
                  <p className="text-sm text-white/60">Events Today</p>
                </div>
              </div>

              <div className="flex items-center gap-4">
                <div className="p-3 rounded-lg bg-neon-purple/20 border border-neon-purple/50">
                  <HiMail className="h-6 w-6 text-neon-purple" />
                </div>
                <div>
                  <p className="text-2xl font-bold">{summary.emails_count}</p>
                  <p className="text-sm text-white/60">Emails to Review</p>
                </div>
              </div>

              <div className="flex items-center gap-4">
                <div className="p-3 rounded-lg bg-neon-pink/20 border border-neon-pink/50">
                  <HiCheckCircle className="h-6 w-6 text-neon-pink" />
                </div>
                <div>
                  <p className="text-2xl font-bold">{summary.tasks_count}</p>
                  <p className="text-sm text-white/60">Pending Tasks</p>
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}
