import { NextResponse } from "next/server";

export async function POST() {
  // Simulate analysis delay
  await new Promise((r) => setTimeout(r, 2000));
  return NextResponse.json({
    comments_analyzed: Math.floor(Math.random() * 20) + 10,
    opportunities_found: Math.floor(Math.random() * 3) + 1,
    opportunities_updated: Math.floor(Math.random() * 2),
    duration_seconds: 2.0,
  });
}
