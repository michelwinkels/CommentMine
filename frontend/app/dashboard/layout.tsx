"use client";

import Link from "next/link";
import { Search, LayoutDashboard, Settings, LogOut } from "lucide-react";

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen gradient-bg flex">
      {/* Sidebar */}
      <aside className="w-64 shrink-0 border-r border-white/5 glass p-6 flex flex-col">
        <Link href="/" className="flex items-center gap-2 mb-10">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-500 to-gold-400 flex items-center justify-center">
            <Search className="w-4 h-4 text-white" />
          </div>
          <span className="text-lg font-bold">CommentMine</span>
        </Link>

        <nav className="flex-1 space-y-1">
          <Link
            href="/dashboard"
            className="flex items-center gap-3 px-3 py-2.5 rounded-lg bg-brand-500/10 text-brand-300 text-sm font-medium"
          >
            <LayoutDashboard className="w-4 h-4" />
            Dashboard
          </Link>
          <Link
            href="/dashboard"
            className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-white/40 hover:text-white/70 hover:bg-white/5 text-sm transition"
          >
            <Search className="w-4 h-4" />
            Opportunities
          </Link>
          <Link
            href="/dashboard"
            className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-white/40 hover:text-white/70 hover:bg-white/5 text-sm transition"
          >
            <Settings className="w-4 h-4" />
            Sources
          </Link>
        </nav>

        <div className="pt-4 border-t border-white/5">
          <button className="flex items-center gap-3 px-3 py-2.5 text-white/30 hover:text-white/60 text-sm transition w-full">
            <LogOut className="w-4 h-4" />
            Sign out
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-auto">{children}</main>
    </div>
  );
}
