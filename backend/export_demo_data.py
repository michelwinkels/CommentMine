"""Export real data to frontend demo-data.ts for Vercel deployment."""
import json
import urllib.request
import sys

API = "http://localhost:8000"
OUTPUT = "/Users/michelwinkels/Documents/Vibecoding/CommentMine/frontend/app/api/demo-data.ts"

# Fetch opportunities
with urllib.request.urlopen(f"{API}/api/opportunities") as resp:
    opps = json.loads(resp.read())

# Filter out false positives
exclude = ["Reddit Magic Really Works"]
opps = [o for o in opps if not any(e in o["title"] for e in exclude)]

# Fetch dashboard stats
with urllib.request.urlopen(f"{API}/api/analytics/dashboard") as resp:
    stats = json.loads(resp.read())

# Fetch top 10 comments per opportunity
opp_comments = {}
for opp in opps:
    try:
        with urllib.request.urlopen(f"{API}/api/opportunities/{opp['id']}") as resp:
            detail = json.loads(resp.read())
            comments = detail.get("comments", [])
            comments.sort(key=lambda c: c.get("upvotes", 0), reverse=True)
            opp_comments[opp["id"]] = comments[:10]
    except Exception as e:
        print(f"Warning: {e}", file=sys.stderr)
        opp_comments[opp["id"]] = []

# Build TypeScript
lines = [
    "// Real data exported from CommentMine backend — scraped from Reddit",
    "// Generated automatically — do not edit manually",
    "",
    "export interface Comment {",
    "  id: number;",
    "  source_id: number;",
    "  source_name: string | null;",
    "  external_id: string;",
    "  content: string;",
    "  author: string | null;",
    "  url: string | null;",
    "  upvotes: number;",
    "  parent_title: string | null;",
    "  timestamp: string | null;",
    "  scraped_at: string | null;",
    "}",
    "",
    "export interface Opportunity {",
    "  id: number;",
    "  title: string;",
    "  problem_statement: string;",
    "  volume: number;",
    "  sentiment_score: number;",
    "  urgency_score: number;",
    "  confidence_score: number;",
    "  willingness_to_pay: string | null;",
    "  competitors: string | null;",
    "  competitor_weaknesses: string | null;",
    "  recommended_business_model: string;",
    "  target_audience: string | null;",
    "  category: string | null;",
    "  status: string;",
    "  total_score: number;",
    "  created_at: string;",
    "  updated_at: string;",
    "  comments?: Comment[];",
    "}",
    "",
    "export interface DashboardStats {",
    "  total_opportunities: number;",
    "  new_this_week: number;",
    "  avg_sentiment: number;",
    "  avg_urgency: number;",
    "  total_comments_scraped: number;",
    "  top_categories: { name: string; count: number }[];",
    "  top_sources: { name: string; count: number }[];",
    "  score_distribution: { range: string; count: number }[];",
    "}",
    "",
]

# Build opportunities array
lines.append("export const DEMO_OPPORTUNITIES: Opportunity[] = [")
for opp in opps:
    comments = opp_comments.get(opp["id"], [])
    lines.append("  {")
    lines.append(f"    id: {opp['id']},")
    lines.append(f"    title: {json.dumps(opp['title'])},")
    lines.append(f"    problem_statement: {json.dumps(opp['problem_statement'])},")
    lines.append(f"    volume: {opp['volume']},")
    lines.append(f"    sentiment_score: {opp['sentiment_score']},")
    lines.append(f"    urgency_score: {opp['urgency_score']},")
    lines.append(f"    confidence_score: {opp['confidence_score']},")
    lines.append(f"    willingness_to_pay: {json.dumps(opp['willingness_to_pay'])},")
    lines.append(f"    competitors: {json.dumps(opp['competitors'])},")
    lines.append(f"    competitor_weaknesses: {json.dumps(opp['competitor_weaknesses'])},")
    lines.append(f"    recommended_business_model: {json.dumps(opp['recommended_business_model'])},")
    lines.append(f"    target_audience: {json.dumps(opp['target_audience'])},")
    lines.append(f"    category: {json.dumps(opp['category'])},")
    lines.append(f"    status: {json.dumps(opp['status'])},")
    lines.append(f"    total_score: {opp['total_score']},")
    lines.append(f"    created_at: {json.dumps(opp['created_at'])},")
    lines.append(f"    updated_at: {json.dumps(opp['updated_at'])},")
    lines.append("    comments: [")
    for c in comments:
        content = c["content"][:500]
        lines.append("      {")
        lines.append(f"        id: {c['id']},")
        lines.append(f"        source_id: {c['source_id']},")
        lines.append(f"        source_name: {json.dumps(c.get('source_name'))},")
        lines.append(f"        external_id: {json.dumps(c['external_id'])},")
        lines.append(f"        content: {json.dumps(content)},")
        lines.append(f"        author: {json.dumps(c.get('author'))},")
        lines.append(f"        url: {json.dumps(c.get('url'))},")
        lines.append(f"        upvotes: {c.get('upvotes', 0)},")
        lines.append(f"        parent_title: {json.dumps(c.get('parent_title'))},")
        lines.append(f"        timestamp: {json.dumps(c.get('timestamp'))},")
        lines.append(f"        scraped_at: {json.dumps(c.get('scraped_at'))},")
        lines.append("      },")
    lines.append("    ],")
    lines.append("  },")
lines.append("];")
lines.append("")

# Build stats
lines.append(f"export const DEMO_STATS: DashboardStats = {json.dumps(stats, indent=2)};")
lines.append("")

with open(OUTPUT, "w") as f:
    f.write("\n".join(lines))

total_comments = sum(len(opp_comments.get(o["id"], [])) for o in opps)
print(f"Exported {len(opps)} opportunities with {total_comments} comments to demo-data.ts")
