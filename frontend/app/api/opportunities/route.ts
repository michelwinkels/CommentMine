import { NextRequest, NextResponse } from "next/server";
import { DEMO_OPPORTUNITIES } from "../demo-data";

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  const sortBy = searchParams.get("sort_by") || "total_score";
  const limit = parseInt(searchParams.get("limit") || "50");
  const offset = parseInt(searchParams.get("offset") || "0");
  const minScore = parseFloat(searchParams.get("min_score") || "0");
  const category = searchParams.get("category");
  const status = searchParams.get("status");

  let filtered = [...DEMO_OPPORTUNITIES];

  if (minScore > 0) {
    filtered = filtered.filter((o) => o.total_score >= minScore);
  }
  if (category) {
    filtered = filtered.filter((o) =>
      o.category?.toLowerCase().includes(category.toLowerCase())
    );
  }
  if (status) {
    filtered = filtered.filter((o) => o.status === status);
  }

  const sortKey = sortBy as keyof (typeof filtered)[0];
  filtered.sort((a, b) => {
    const aVal = a[sortKey] ?? 0;
    const bVal = b[sortKey] ?? 0;
    if (typeof aVal === "number" && typeof bVal === "number") return bVal - aVal;
    return String(bVal).localeCompare(String(aVal));
  });

  return NextResponse.json(filtered.slice(offset, offset + limit));
}
