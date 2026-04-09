// Demo data for standalone Vercel deployment (no Python backend needed)

export interface Opportunity {
  id: number;
  title: string;
  problem_statement: string;
  volume: number;
  sentiment_score: number;
  urgency_score: number;
  confidence_score: number;
  willingness_to_pay: string | null;
  competitors: string | null;
  competitor_weaknesses: string | null;
  recommended_business_model: string;
  target_audience: string | null;
  category: string | null;
  status: string;
  total_score: number;
  created_at: string;
  updated_at: string;
}

export interface DashboardStats {
  total_opportunities: number;
  new_this_week: number;
  avg_sentiment: number;
  avg_urgency: number;
  total_comments_scraped: number;
  top_categories: { name: string; count: number }[];
  top_sources: { name: string; count: number }[];
  score_distribution: { range: string; count: number }[];
}

const now = new Date().toISOString();

export const DEMO_OPPORTUNITIES: Opportunity[] = [
  {
    id: 1,
    title: "AI Invoice Reconciliation for Solopreneurs",
    problem_statement:
      "Solo founders and small businesses need a simple tool to auto-reconcile invoices across Stripe, PayPal, and bank accounts — existing solutions like QuickBooks and Xero are overly complex.",
    volume: 847,
    sentiment_score: -0.6,
    urgency_score: 0.85,
    confidence_score: 0.82,
    willingness_to_pay: "$30-50/month",
    competitors: JSON.stringify(["QuickBooks", "Xero", "FreshBooks", "Wave"]),
    competitor_weaknesses:
      "Too complex for solo users, expensive per-seat pricing, poor multi-payment-platform integration",
    recommended_business_model: "saas",
    target_audience: "Solo founders, freelancers, small business owners",
    category: "FinTech / Accounting",
    status: "new",
    total_score: 87.3,
    created_at: now,
    updated_at: now,
  },
  {
    id: 2,
    title: "Cross-Platform AI Meeting Summarizer",
    problem_statement:
      "Professionals using multiple video platforms (Zoom, Teams, Meet) need a single AI summarizer that works across all of them — current tools only support one platform well.",
    volume: 2103,
    sentiment_score: -0.4,
    urgency_score: 0.9,
    confidence_score: 0.88,
    willingness_to_pay: "$20-40/month",
    competitors: JSON.stringify(["Otter.ai", "Fireflies.ai", "Grain", "tl;dv"]),
    competitor_weaknesses:
      "Platform-specific, poor cross-platform support, inaccurate summaries for technical meetings",
    recommended_business_model: "saas",
    target_audience:
      "Remote professionals, consultants, agencies working with multiple clients",
    category: "Productivity / AI",
    status: "new",
    total_score: 84.1,
    created_at: now,
    updated_at: now,
  },
  {
    id: 3,
    title: "SaaS Subscription Optimizer for SMBs",
    problem_statement:
      "Small businesses with 20-50+ SaaS subscriptions need a tool that monitors spending, finds cheaper alternatives, and auto-negotiates pricing.",
    volume: 1567,
    sentiment_score: -0.7,
    urgency_score: 0.8,
    confidence_score: 0.79,
    willingness_to_pay: "$99-149/month",
    competitors: JSON.stringify(["Cledara", "Zylo", "Productiv", "Vendr"]),
    competitor_weaknesses:
      "Don't find alternatives, no auto-negotiation, enterprise-focused pricing",
    recommended_business_model: "saas",
    target_audience: "SMB operations managers, startup CTOs, finance leads",
    category: "SaaS Management",
    status: "new",
    total_score: 82.7,
    created_at: now,
    updated_at: now,
  },
  {
    id: 4,
    title: "AI Real Estate Listing Analyzer",
    problem_statement:
      "Home buyers want AI that analyzes listing photos to reveal the true condition of properties, beyond misleading descriptions like 'recently renovated'.",
    volume: 1845,
    sentiment_score: -0.3,
    urgency_score: 0.7,
    confidence_score: 0.75,
    willingness_to_pay: "Freemium / $10-20/month",
    competitors: JSON.stringify(["Zillow", "Redfin", "Realtor.com"]),
    competitor_weaknesses:
      "No AI photo analysis, rely on agent descriptions, no independent quality assessment",
    recommended_business_model: "saas",
    target_audience: "Home buyers, real estate investors, renters",
    category: "Real Estate / AI",
    status: "new",
    total_score: 78.5,
    created_at: now,
    updated_at: now,
  },
  {
    id: 5,
    title: "Smart Pet Health Platform with Vet Integration",
    problem_statement:
      "Pet owners want a comprehensive health tracking app with AI symptom checking, vet system integration, and accurate food/nutrition tracking.",
    volume: 1203,
    sentiment_score: -0.5,
    urgency_score: 0.75,
    confidence_score: 0.72,
    willingness_to_pay: "$15-25/month per pet",
    competitors: JSON.stringify(["PetDesk", "Pawprint", "Pet First Aid"]),
    competitor_weaknesses:
      "No vet system integration, poor AI symptom checking, inaccurate food databases",
    recommended_business_model: "saas",
    target_audience: "Pet owners, multi-pet households",
    category: "Health & Wellness / Pets",
    status: "new",
    total_score: 74.2,
    created_at: now,
    updated_at: now,
  },
  {
    id: 6,
    title: "Budget-Aware AI Meal Planner",
    problem_statement:
      "People want meal planning that accounts for local grocery store prices and sales — not generic recipes assuming premium ingredients.",
    volume: 934,
    sentiment_score: -0.4,
    urgency_score: 0.65,
    confidence_score: 0.7,
    willingness_to_pay: "$15-25/month",
    competitors: JSON.stringify(["Mealime", "Eat This Much", "PlateJoy"]),
    competitor_weaknesses:
      "No local price integration, assume expensive ingredients, no sale tracking",
    recommended_business_model: "saas",
    target_audience: "Budget-conscious families, health-conscious shoppers",
    category: "Food & Nutrition",
    status: "new",
    total_score: 71.8,
    created_at: now,
    updated_at: now,
  },
  {
    id: 7,
    title: "Freelancer Contract & Payment Platform",
    problem_statement:
      "Freelancers need a simple, professional contract builder with templates, e-signatures, and payment milestone tracking — existing tools are either overkill or unprofessional.",
    volume: 756,
    sentiment_score: -0.5,
    urgency_score: 0.7,
    confidence_score: 0.68,
    willingness_to_pay: "$25-35/month",
    competitors: JSON.stringify([
      "DocuSign",
      "HelloSign",
      "Bonsai",
      "HoneyBook",
    ]),
    competitor_weaknesses:
      "DocuSign is overkill, Bonsai tries to do everything, no good middle ground",
    recommended_business_model: "saas",
    target_audience: "Freelance developers, designers, consultants",
    category: "Freelance / Business Tools",
    status: "new",
    total_score: 69.4,
    created_at: now,
    updated_at: now,
  },
  {
    id: 8,
    title: "SMB Inventory Management Middle Ground",
    problem_statement:
      "Small e-commerce sellers ($50K-200K/year) need affordable inventory management with multi-channel sync — existing tools are either free/basic or $300+/month enterprise.",
    volume: 612,
    sentiment_score: -0.6,
    urgency_score: 0.7,
    confidence_score: 0.73,
    willingness_to_pay: "$49-79/month",
    competitors: JSON.stringify([
      "QuickBooks Commerce",
      "Cin7",
      "Ordoro",
      "inFlow",
    ]),
    competitor_weaknesses:
      "QuickBooks inventory is limited, Cin7 is too expensive, gap in the middle market",
    recommended_business_model: "saas",
    target_audience: "Small e-commerce sellers, Shopify/Amazon sellers",
    category: "E-commerce / Inventory",
    status: "new",
    total_score: 67.9,
    created_at: now,
    updated_at: now,
  },
  {
    id: 9,
    title: "Async Standup Tool with AI Context",
    problem_statement:
      "Remote teams need async standup software with AI that understands project context and generates meaningful summaries — Slack is noisy and Loom lacks organization.",
    volume: 672,
    sentiment_score: -0.3,
    urgency_score: 0.6,
    confidence_score: 0.65,
    willingness_to_pay: "$8-15/user/month",
    competitors: JSON.stringify(["Geekbot", "Standuply", "Range", "Friday"]),
    competitor_weaknesses:
      "No real AI understanding, just forms in Slack, don't understand project context",
    recommended_business_model: "saas",
    target_audience: "Remote engineering and product teams",
    category: "Productivity / Remote Work",
    status: "new",
    total_score: 63.2,
    created_at: now,
    updated_at: now,
  },
  {
    id: 10,
    title: "Neighborhood Skill Exchange Platform",
    problem_statement:
      "Local communities want a structured platform to exchange skills (web dev for plumbing, tutoring for gardening) — existing platforms are cash-only or unstructured.",
    volume: 523,
    sentiment_score: 0.5,
    urgency_score: 0.45,
    confidence_score: 0.55,
    willingness_to_pay: "Freemium",
    competitors: JSON.stringify([
      "TaskRabbit",
      "Nextdoor",
      "Timebanking.org",
    ]),
    competitor_weaknesses:
      "TaskRabbit is cash-only, Nextdoor lacks barter structure, timebanks are clunky",
    recommended_business_model: "marketplace",
    target_audience: "Local communities, neighborhood groups",
    category: "Community / Marketplace",
    status: "new",
    total_score: 48.6,
    created_at: now,
    updated_at: now,
  },
  {
    id: 11,
    title: "Executive Mentorship Matching Platform",
    problem_statement:
      "Small business owners want modern, Tinder-like matching with retired executives for mentorship — existing services like SCORE are bureaucratic and hard to navigate.",
    volume: 445,
    sentiment_score: 0.3,
    urgency_score: 0.5,
    confidence_score: 0.58,
    willingness_to_pay: "$150-200/month",
    competitors: JSON.stringify(["SCORE", "MicroMentor", "Clarity.fm"]),
    competitor_weaknesses:
      "SCORE is bureaucratic, MicroMentor is small, Clarity.fm is pay-per-call not mentorship",
    recommended_business_model: "marketplace",
    target_audience: "Small business owners, first-time founders",
    category: "Business / Mentorship",
    status: "new",
    total_score: 52.1,
    created_at: now,
    updated_at: now,
  },
];

export const DEMO_STATS: DashboardStats = {
  total_opportunities: DEMO_OPPORTUNITIES.length,
  new_this_week: DEMO_OPPORTUNITIES.length,
  avg_sentiment: -0.39,
  avg_urgency: 0.72,
  total_comments_scraped: 68,
  top_categories: [
    { name: "FinTech / Accounting", count: 2 },
    { name: "SaaS Management", count: 1 },
    { name: "Real Estate / AI", count: 1 },
    { name: "Productivity / AI", count: 1 },
    { name: "Productivity / Remote Work", count: 1 },
    { name: "Health & Wellness / Pets", count: 1 },
    { name: "Freelance / Business Tools", count: 1 },
    { name: "Food & Nutrition", count: 1 },
    { name: "E-commerce / Inventory", count: 1 },
    { name: "Community / Marketplace", count: 1 },
  ],
  top_sources: [
    { name: "r/Entrepreneur", count: 21 },
    { name: "r/SaaS", count: 17 },
    { name: "r/indiehackers", count: 12 },
    { name: "r/startups", count: 9 },
    { name: "r/AppIdeas", count: 5 },
    { name: "r/SomebodyMakeThis", count: 4 },
  ],
  score_distribution: [
    { range: "0-10", count: 0 },
    { range: "10-20", count: 0 },
    { range: "20-30", count: 0 },
    { range: "30-40", count: 0 },
    { range: "40-50", count: 1 },
    { range: "50-60", count: 1 },
    { range: "60-70", count: 3 },
    { range: "70-80", count: 3 },
    { range: "80-90", count: 3 },
    { range: "90-100", count: 0 },
  ],
};
