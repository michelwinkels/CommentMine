import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "CommentMine — Discover Hidden Market Opportunities",
  description:
    "AI-powered platform that mines public comments to find validated business opportunities hiding in plain sight.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-surface-950 text-white">{children}</body>
    </html>
  );
}
