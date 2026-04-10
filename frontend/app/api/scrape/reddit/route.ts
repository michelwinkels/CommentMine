import { NextRequest, NextResponse } from "next/server";

export async function POST(request: NextRequest) {
  // Simulate scraping delay — demo mode returns fake results
  const body = await request.json().catch(() => ({}));
  const niche = body.niche || "general";
  await new Promise((r) => setTimeout(r, 1500));
  return NextResponse.json({
    comments_scraped: Math.floor(Math.random() * 30) + 5,
    source: "reddit",
    niche,
    duration_seconds: 1.5,
  });
}
