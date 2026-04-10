import { NextRequest, NextResponse } from "next/server";

export async function POST(request: NextRequest) {
  const body = await request.json().catch(() => ({}));
  const url: string = body.url || "";

  // Basic validation
  if (!url.includes("reddit.com/")) {
    return NextResponse.json({
      error: "Invalid Reddit URL",
      comments_scraped: 0,
      duration_seconds: 0,
    });
  }

  // Simulate scraping delay — demo mode
  await new Promise((r) => setTimeout(r, 1200));

  // Parse URL type
  const postMatch = url.match(/\/r\/([^/]+)\/comments\/([^/]+)/);
  const subMatch = url.match(/\/r\/([^/]+)/);

  if (postMatch) {
    return NextResponse.json({
      comments_scraped: Math.floor(Math.random() * 40) + 10,
      url_type: "post",
      subreddit: postMatch[1],
      post_title: "Example Reddit Post",
      duration_seconds: 1.2,
    });
  }

  if (subMatch) {
    return NextResponse.json({
      comments_scraped: Math.floor(Math.random() * 30) + 5,
      url_type: "subreddit",
      subreddit: subMatch[1],
      duration_seconds: 1.2,
    });
  }

  return NextResponse.json({
    error: "Could not parse Reddit URL",
    comments_scraped: 0,
    duration_seconds: 0,
  });
}
