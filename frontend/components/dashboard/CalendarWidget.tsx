"use client"

import { motion } from "framer-motion"
import { HiCalendar, HiClock, HiLocationMarker, HiVideoCamera } from "react-icons/hi"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

interface CalendarEvent {
  id: string
  subject: string
  start: string
  end: string
  location?: string
  organizer?: string
  is_online_meeting: boolean
}

interface CalendarWidgetProps {
  events: CalendarEvent[]
}

export default function CalendarWidget({ events }: CalendarWidgetProps) {
  const formatTime = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleTimeString("en-US", {
      hour: "numeric",
      minute: "2-digit",
      hour12: true,
    })
  }

  return (
    <motion.div
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: 0.2 }}
    >
      <Card className="border-neon-cyan/30 h-full">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <HiCalendar className="h-5 w-5 text-neon-cyan" />
            Today's Schedule
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 max-h-96 overflow-y-auto">
          {events.length === 0 ? (
            <p className="text-white/40 text-center py-8">No events scheduled for today</p>
          ) : (
            events.map((event, index) => (
              <motion.div
                key={event.id}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.3 + index * 0.1 }}
                className="p-4 rounded-lg bg-white/5 border border-white/10 hover:border-neon-cyan/50 transition-all"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <h4 className="font-semibold text-white">{event.subject}</h4>
                    <div className="flex items-center gap-4 mt-2 text-sm text-white/60">
                      <div className="flex items-center gap-1">
                        <HiClock className="h-4 w-4" />
                        {formatTime(event.start)} - {formatTime(event.end)}
                      </div>
                      {event.location && (
                        <div className="flex items-center gap-1">
                          <HiLocationMarker className="h-4 w-4" />
                          {event.location}
                        </div>
                      )}
                    </div>
                    {event.organizer && (
                      <p className="text-xs text-white/40 mt-1">
                        Organized by {event.organizer}
                      </p>
                    )}
                  </div>
                  {event.is_online_meeting && (
                    <HiVideoCamera className="h-5 w-5 text-neon-cyan flex-shrink-0 ml-2" />
                  )}
                </div>
              </motion.div>
            ))
          )}
        </CardContent>
      </Card>
    </motion.div>
  )
}
