"use client"

import { motion } from "framer-motion"
import { HiMail, HiPaperClip, HiExclamation } from "react-icons/hi"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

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
}

interface EmailsWidgetProps {
  emails: Email[]
}

export default function EmailsWidget({ emails }: EmailsWidgetProps) {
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

  return (
    <motion.div
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: 0.2 }}
    >
      <Card className="border-neon-purple/30 h-full">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <HiMail className="h-5 w-5 text-neon-purple" />
            Emails Requiring Response
          </CardTitle>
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
