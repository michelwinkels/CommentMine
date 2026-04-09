import { NextResponse } from "next/server";

export async function POST() {
  // Simulate scraping delay
  await new Promise((r) => setTimeout(r, 1500));
  return NextResponse.json({
    comments_scraped: Math.floor(Math.random() * 30) + 5,
    source: "reddit",
    duration_seconds: 1.5,
  });
}
