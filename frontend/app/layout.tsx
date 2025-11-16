import type { Metadata } from "next"
import "./globals.css"

export const metadata: Metadata = {
  title: "Personal Agent",
  description: "Your intelligent daily assistant",
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
