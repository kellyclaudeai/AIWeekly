import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'AI Weekly Admin Dashboard',
  description: 'Admin dashboard for reviewing AI tool ratings and reviews',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
