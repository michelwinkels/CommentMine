import { NextResponse } from "next/server";

const NICHES = [
  { key: "general", label: "General (all startup subs)" },
  { key: "saas", label: "SaaS & Software" },
  { key: "ecommerce", label: "E-commerce & Retail" },
  { key: "health", label: "Health & Fitness" },
  { key: "fintech", label: "FinTech & Finance" },
  { key: "education", label: "Education & Learning" },
  { key: "realestate", label: "Real Estate & PropTech" },
  { key: "food", label: "Food & Restaurants" },
  { key: "marketing", label: "Marketing & Growth" },
  { key: "freelancing", label: "Freelancing & Remote Work" },
  { key: "ai", label: "AI & Automation" },
];

export async function GET() {
  return NextResponse.json(NICHES);
}
