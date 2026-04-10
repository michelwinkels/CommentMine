"use client";

import { useEffect, useState, useCallback } from "react";
import {
  ArrowUpRight,
  BarChart3,
  Brain,
  Link,
  Loader2,
  MessageSquare,
  RefreshCw,
  Search,
  Sparkles,
  TrendingUp,
  Zap,
  ChevronDown,
  ExternalLink,
  Target,
} from "lucide-react";
import clsx from "clsx";

// ---------- Niche definitions ----------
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
] as const;

// ---------- Types ----------
interface Comment {
  id: number;
  source_id: number;
  source_name: string | null;
  external_id: string;
  content: string;
  author: string | null;
  url: string | null;
  upvotes: number;
  parent_title: string | null;
  timestamp: string | null;
  scraped_at: string;
}

interface Opportunity {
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
  comments?: Comment[];
}

interface DashboardStats {
  total_opportunities: number;
  new_this_week: number;
  avg_sentiment: number;
  avg_urgency: number;
  total_comments_scraped: number;
  top_categories: { name: string; count: number }[];
  top_sources: { name: string; count: number }[];
  score_distribution: { range: string; count: number }[];
}

// ---------- API helpers ----------
const API = "/api";

async function fetchJSON<T>(url: string, opts?: RequestInit): Promise<T> {
  const res = await fetch(`${API}${url}`, opts);
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

// ---------- Sub-components ----------

function StatCard({
  label,
  value,
  icon: Icon,
  color = "brand",
  sub,
}: {
  label: string;
  value: string | number;
  icon: any;
  color?: string;
  sub?: string;
}) {
  const colorMap: Record<string, string> = {
    brand: "text-brand-400 bg-brand-500/10",
    green: "text-green-400 bg-green-500/10",
    yellow: "text-yellow-400 bg-yellow-500/10",
    red: "text-red-400 bg-red-500/10",
  };
  return (
    <div className="glass-card p-5 hover:bg-white/[0.06] transition">
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs text-white/40 uppercase tracking-wider font-medium">
          {label}
        </span>
        <div
          className={clsx(
            "w-8 h-8 rounded-lg flex items-center justify-center",
            colorMap[color]
          )}
        >
          <Icon className="w-4 h-4" />
        </div>
      </div>
      <div className="text-2xl font-bold">{value}</div>
      {sub && <div className="text-xs text-white/30 mt-1">{sub}</div>}
    </div>
  );
}

function ScoreBadge({ score }: { score: number }) {
  const color =
    score >= 80
      ? "text-green-400 bg-green-500/10 border-green-500/20"
      : score >= 60
      ? "text-yellow-400 bg-yellow-500/10 border-yellow-500/20"
      : score >= 40
      ? "text-orange-400 bg-orange-500/10 border-orange-500/20"
      : "text-red-400 bg-red-500/10 border-red-500/20";
  return (
    <span
      className={clsx(
        "inline-flex items-center px-2.5 py-1 rounded-lg text-sm font-bold border",
        color
      )}
    >
      {score.toFixed(0)}
    </span>
  );
}

function BusinessModelTag({ model }: { model: string }) {
  const labels: Record<string, string> = {
    saas: "SaaS",
    physical_product: "Physical",
    marketplace: "Marketplace",
    affiliate: "Affiliate",
    info_product: "Info Product",
    service: "Service",
    unknown: "TBD",
  };
  return (
    <span className="text-xs px-2 py-0.5 rounded-full bg-brand-500/10 text-brand-300 border border-brand-500/20">
      {labels[model] || model}
    </span>
  );
}

function OpportunityCard({
  opp,
  onClick,
}: {
  opp: Opportunity;
  onClick: () => void;
}) {
  let competitors: string[] = [];
  try {
    competitors = opp.competitors ? JSON.parse(opp.competitors) : [];
  } catch {
    competitors = opp.competitors ? [opp.competitors] : [];
  }

  return (
    <div
      onClick={onClick}
      className="glass-card p-5 hover:bg-white/[0.06] transition-all cursor-pointer group"
    >
      <div className="flex items-start justify-between gap-4 mb-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <BusinessModelTag model={opp.recommended_business_model} />
            {opp.category && (
              <span className="text-xs text-white/30">{opp.category}</span>
            )}
          </div>
          <h3 className="font-semibold text-white group-hover:text-brand-300 transition truncate">
            {opp.title}
          </h3>
        </div>
        <ScoreBadge score={opp.total_score} />
      </div>

      <p className="text-sm text-white/50 mb-4 line-clamp-2">
        {opp.problem_statement}
      </p>

      <div className="grid grid-cols-3 gap-3 text-center">
        <div>
          <div className="text-xs text-white/30 mb-0.5">Volume</div>
          <div className="text-sm font-semibold">{opp.volume}</div>
        </div>
        <div>
          <div className="text-xs text-white/30 mb-0.5">Urgency</div>
          <div className="text-sm font-semibold">
            {(opp.urgency_score * 100).toFixed(0)}%
          </div>
        </div>
        <div>
          <div className="text-xs text-white/30 mb-0.5">WTP</div>
          <div className="text-sm font-semibold text-gold-400">
            {opp.willingness_to_pay || "—"}
          </div>
        </div>
      </div>

      {competitors.length > 0 && (
        <div className="mt-3 pt-3 border-t border-white/5">
          <div className="text-xs text-white/30 mb-1">Competitors:</div>
          <div className="flex flex-wrap gap-1">
            {competitors.slice(0, 3).map((c, i) => (
              <span
                key={i}
                className="text-xs px-2 py-0.5 rounded bg-white/5 text-white/50"
              >
                {c}
              </span>
            ))}
            {competitors.length > 3 && (
              <span className="text-xs text-white/30">
                +{competitors.length - 3}
              </span>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function OpportunityDetail({
  opp,
  onClose,
}: {
  opp: Opportunity;
  onClose: () => void;
}) {
  const [detail, setDetail] = useState<Opportunity | null>(null);
  const [loadingDetail, setLoadingDetail] = useState(true);

  useEffect(() => {
    setLoadingDetail(true);
    fetchJSON<Opportunity>(`/opportunities/${opp.id}`)
      .then((d) => setDetail(d))
      .catch(() => setDetail(opp))
      .finally(() => setLoadingDetail(false));
  }, [opp.id]);

  const data = detail || opp;
  const comments = data.comments || [];

  let competitors: string[] = [];
  try {
    competitors = data.competitors ? JSON.parse(data.competitors) : [];
  } catch {
    competitors = data.competitors ? [data.competitors] : [];
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div className="glass-card max-w-3xl w-full max-h-[90vh] overflow-auto p-8 relative">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-white/30 hover:text-white transition"
        >
          ✕
        </button>

        <div className="flex items-center gap-3 mb-4">
          <ScoreBadge score={data.total_score} />
          <BusinessModelTag model={data.recommended_business_model} />
          {data.category && (
            <span className="text-xs text-white/30 bg-white/5 px-2 py-0.5 rounded">
              {data.category}
            </span>
          )}
        </div>

        <h2 className="text-2xl font-bold mb-2">{data.title}</h2>
        <p className="text-white/60 mb-6">{data.problem_statement}</p>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          <div className="glass-card p-3 text-center">
            <div className="text-xs text-white/30 mb-1">Volume</div>
            <div className="text-lg font-bold">{data.volume}</div>
            <div className="text-xs text-white/20">mentions</div>
          </div>
          <div className="glass-card p-3 text-center">
            <div className="text-xs text-white/30 mb-1">Urgency</div>
            <div className="text-lg font-bold text-orange-400">
              {(data.urgency_score * 100).toFixed(0)}%
            </div>
          </div>
          <div className="glass-card p-3 text-center">
            <div className="text-xs text-white/30 mb-1">Sentiment</div>
            <div
              className={clsx(
                "text-lg font-bold",
                data.sentiment_score < 0 ? "text-red-400" : "text-green-400"
              )}
            >
              {data.sentiment_score > 0 ? "+" : ""}
              {data.sentiment_score.toFixed(2)}
            </div>
          </div>
          <div className="glass-card p-3 text-center">
            <div className="text-xs text-white/30 mb-1">WTP</div>
            <div className="text-lg font-bold text-gold-400">
              {data.willingness_to_pay || "Unclear"}
            </div>
          </div>
        </div>

        {/* Confidence bar */}
        <div className="mb-6">
          <div className="flex justify-between text-xs text-white/30 mb-1">
            <span>Confidence</span>
            <span>{(data.confidence_score * 100).toFixed(0)}%</span>
          </div>
          <div className="h-2 rounded-full bg-white/5 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-brand-500 to-gold-400"
              style={{ width: `${data.confidence_score * 100}%` }}
            />
          </div>
        </div>

        {competitors.length > 0 && (
          <div className="mb-6">
            <h4 className="text-sm font-semibold text-white/60 mb-2">
              Competitors
            </h4>
            <div className="flex flex-wrap gap-2">
              {competitors.map((c, i) => (
                <span
                  key={i}
                  className="px-3 py-1 rounded-lg bg-white/5 text-white/60 text-sm"
                >
                  {c}
                </span>
              ))}
            </div>
          </div>
        )}

        {data.competitor_weaknesses && (
          <div className="mb-6">
            <h4 className="text-sm font-semibold text-white/60 mb-2">
              Competitor Weaknesses
            </h4>
            <p className="text-sm text-white/40 glass-card p-3">
              {data.competitor_weaknesses}
            </p>
          </div>
        )}

        {data.target_audience && (
          <div className="mb-6">
            <h4 className="text-sm font-semibold text-white/60 mb-2">
              Target Audience
            </h4>
            <p className="text-sm text-white/40">{data.target_audience}</p>
          </div>
        )}

        {/* Evidence / Source Comments */}
        <div className="mb-6">
          <h4 className="text-sm font-semibold text-white/60 mb-3 flex items-center gap-2">
            <MessageSquare className="w-4 h-4" />
            Source Evidence
            {comments.length > 0 && (
              <span className="text-xs font-normal text-white/30 bg-white/5 px-2 py-0.5 rounded-full">
                {comments.length} comment{comments.length !== 1 ? "s" : ""}
              </span>
            )}
          </h4>

          {loadingDetail ? (
            <div className="flex items-center justify-center py-6">
              <Loader2 className="w-5 h-5 text-brand-400 animate-spin" />
              <span className="ml-2 text-xs text-white/30">Loading evidence...</span>
            </div>
          ) : comments.length === 0 ? (
            <p className="text-xs text-white/20 glass-card p-4 text-center">
              No source comments linked yet. Run Scrape + Analyze to collect evidence.
            </p>
          ) : (
            <div className="space-y-3 max-h-80 overflow-y-auto pr-1">
              {comments.map((comment) => {
                const isPost = comment.content.startsWith("[Post]");
                const displayContent = isPost
                  ? comment.content.slice(7)
                  : comment.content;

                return (
                  <div
                    key={comment.id}
                    className="glass-card p-4 border-l-2 border-brand-500/30 hover:border-brand-400/60 transition"
                  >
                    <div className="flex items-center gap-2 mb-2 flex-wrap">
                      {comment.source_name && (
                        <span className="text-xs px-2 py-0.5 rounded-full bg-brand-500/15 text-brand-300 font-medium">
                          {comment.source_name}
                        </span>
                      )}
                      {isPost && (
                        <span className="text-xs px-2 py-0.5 rounded-full bg-purple-500/15 text-purple-300">
                          Post
                        </span>
                      )}
                      {comment.author && (
                        <span className="text-xs text-white/30">
                          u/{comment.author}
                        </span>
                      )}
                      <span className="text-xs text-white/20 flex items-center gap-0.5">
                        <ArrowUpRight className="w-3 h-3" />
                        {comment.upvotes}
                      </span>
                      {comment.timestamp && (
                        <span className="text-xs text-white/15">
                          {new Date(comment.timestamp).toLocaleDateString()}
                        </span>
                      )}
                    </div>

                    {comment.parent_title && (
                      <div className="text-xs text-white/25 mb-1.5 truncate italic">
                        Re: {comment.parent_title}
                      </div>
                    )}

                    <p className="text-sm text-white/50 leading-relaxed line-clamp-4">
                      {displayContent}
                    </p>

                    {comment.url && (
                      <a
                        href={comment.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 mt-2 text-xs text-brand-400 hover:text-brand-300 transition"
                      >
                        <ExternalLink className="w-3 h-3" />
                        View on Reddit
                      </a>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>

        <div className="text-xs text-white/20 text-right">
          Discovered: {new Date(data.created_at).toLocaleDateString()}
        </div>
      </div>
    </div>
  );
}

function ScoreDistribution({
  data,
}: {
  data: { range: string; count: number }[];
}) {
  const max = Math.max(...data.map((d) => d.count), 1);
  return (
    <div className="glass-card p-5">
      <h3 className="text-sm font-semibold text-white/60 mb-4">
        Score Distribution
      </h3>
      <div className="flex items-end gap-1.5 h-24">
        {data.map((d, i) => (
          <div key={i} className="flex-1 flex flex-col items-center gap-1">
            <div
              className="w-full rounded-t bg-gradient-to-t from-brand-600 to-brand-400 transition-all hover:opacity-80"
              style={{ height: `${(d.count / max) * 100}%`, minHeight: d.count > 0 ? "4px" : "0" }}
              title={`${d.range}: ${d.count}`}
            />
            <span className="text-[10px] text-white/20">
              {d.range.split("-")[0]}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

// ---------- Main Dashboard ----------
export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [opportunities, setOpportunities] = useState<Opportunity[]>([]);
  const [selected, setSelected] = useState<Opportunity | null>(null);
  const [loading, setLoading] = useState(true);
  const [scraping, setScraping] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sortBy, setSortBy] = useState("total_score");
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [selectedNiche, setSelectedNiche] = useState("general");
  const [showNicheMenu, setShowNicheMenu] = useState(false);
  const [redditUrl, setRedditUrl] = useState("");
  const [scrapingUrl, setScrapingUrl] = useState(false);

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [s, o] = await Promise.all([
        fetchJSON<DashboardStats>("/analytics/dashboard"),
        fetchJSON<Opportunity[]>(`/opportunities?sort_by=${sortBy}&limit=50`),
      ]);
      setStats(s);
      setOpportunities(o);
    } catch (err: any) {
      setError(
        "Could not connect to API. Make sure the backend is running on port 8000."
      );
    } finally {
      setLoading(false);
    }
  }, [sortBy]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleScrape = async () => {
    setScraping(true);
    setShowNicheMenu(false);
    setStatusMessage(null);
    const nicheLabel = NICHES.find((n) => n.key === selectedNiche)?.label || selectedNiche;
    try {
      const result = await fetchJSON<any>("/scrape/reddit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          niche: selectedNiche,
          limit: 50,
        }),
      });
      setStatusMessage(
        `✓ ${nicheLabel}: scraped ${result.comments_scraped} comments in ${result.duration_seconds}s`
      );
      await loadData();
    } catch (err: any) {
      setStatusMessage("✗ Scrape failed — check backend logs");
    } finally {
      setScraping(false);
    }
  };

  const handleAnalyze = async () => {
    setAnalyzing(true);
    setStatusMessage(null);
    try {
      const result = await fetchJSON<any>("/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ max_comments: 50 }),
      });
      setStatusMessage(
        `✓ Analyzed ${result.comments_analyzed} comments → ${result.opportunities_found} new opportunities (${result.duration_seconds}s)`
      );
      await loadData();
    } catch (err: any) {
      setStatusMessage("✗ Analysis failed — check backend logs");
    } finally {
      setAnalyzing(false);
    }
  };

  const handleScrapeUrl = async () => {
    const url = redditUrl.trim();
    if (!url) return;
    if (!url.includes("reddit.com/")) {
      setStatusMessage("✗ Enter a valid Reddit URL (e.g. reddit.com/r/...)");
      return;
    }
    setScrapingUrl(true);
    setStatusMessage(null);
    try {
      const result = await fetchJSON<any>("/scrape/url", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
      });
      if (result.error) {
        setStatusMessage(`✗ ${result.error}`);
      } else {
        const label =
          result.url_type === "post"
            ? `post "${result.post_title?.slice(0, 60) || ""}"`
            : `r/${result.subreddit}`;
        setStatusMessage(
          `✓ Scraped ${result.comments_scraped} comments from ${label} (${result.duration_seconds}s)`
        );
        setRedditUrl("");
      }
      await loadData();
    } catch (err: any) {
      setStatusMessage("✗ URL scrape failed — check backend logs");
    } finally {
      setScrapingUrl(false);
    }
  };

  // Error / loading states
  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Loader2 className="w-8 h-8 text-brand-400 animate-spin" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-4 p-8">
        <div className="glass-card p-8 text-center max-w-md">
          <div className="w-12 h-12 rounded-full bg-red-500/10 flex items-center justify-center mx-auto mb-4">
            <Zap className="w-6 h-6 text-red-400" />
          </div>
          <h3 className="text-lg font-bold mb-2">Backend not connected</h3>
          <p className="text-sm text-white/40 mb-4">{error}</p>
          <code className="block text-xs text-brand-300 bg-surface-900 p-3 rounded-lg mb-4 text-left">
            cd backend
            <br />
            pip install -r requirements.txt
            <br />
            uvicorn app.main:app --reload
          </code>
          <button
            onClick={loadData}
            className="px-6 py-2 rounded-lg bg-brand-600 hover:bg-brand-500 text-sm font-medium transition"
          >
            Retry Connection
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="p-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <p className="text-sm text-white/40">
            Market opportunities mined from public comments
          </p>
        </div>
        <div className="flex items-center gap-3">
          {statusMessage && (
            <span
              className={clsx(
                "text-xs px-3 py-1.5 rounded-lg max-w-sm truncate",
                statusMessage.startsWith("✓")
                  ? "bg-green-500/10 text-green-400"
                  : "bg-red-500/10 text-red-400"
              )}
            >
              {statusMessage}
            </span>
          )}
          <div className="relative">
            <div className="flex items-center">
              <button
                onClick={handleScrape}
                disabled={scraping}
                className="flex items-center gap-2 px-4 py-2 rounded-l-lg glass hover:bg-white/10 text-sm font-medium transition disabled:opacity-50"
              >
                {scraping ? (
                  <Loader2 className="w-4 h-4 animate-spin" />
                ) : (
                  <Search className="w-4 h-4" />
                )}
                Scrape
              </button>
              <button
                onClick={() => setShowNicheMenu(!showNicheMenu)}
                className="flex items-center gap-1 px-2 py-2 rounded-r-lg glass hover:bg-white/10 text-sm font-medium transition border-l border-white/10"
              >
                <Target className="w-3.5 h-3.5 text-brand-400" />
                <span className="text-xs text-white/50 max-w-[100px] truncate">
                  {NICHES.find((n) => n.key === selectedNiche)?.label.split(" ")[0] || "General"}
                </span>
                <ChevronDown className="w-3 h-3 text-white/30" />
              </button>
            </div>
            {showNicheMenu && (
              <div className="absolute right-0 top-full mt-1 w-64 glass-card border border-white/10 rounded-xl py-1 z-50 shadow-2xl max-h-80 overflow-y-auto">
                <div className="px-3 py-2 text-[10px] uppercase tracking-wider text-white/30 font-semibold">
                  Select Niche
                </div>
                {NICHES.map((niche) => (
                  <button
                    key={niche.key}
                    onClick={() => {
                      setSelectedNiche(niche.key);
                      setShowNicheMenu(false);
                    }}
                    className={clsx(
                      "w-full text-left px-3 py-2 text-sm hover:bg-white/5 transition flex items-center gap-2",
                      selectedNiche === niche.key
                        ? "text-brand-400 bg-brand-500/5"
                        : "text-white/60"
                    )}
                  >
                    {selectedNiche === niche.key && (
                      <span className="w-1.5 h-1.5 rounded-full bg-brand-400" />
                    )}
                    {niche.label}
                  </button>
                ))}
              </div>
            )}
          </div>
          <button
            onClick={handleAnalyze}
            disabled={analyzing}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-brand-600 hover:bg-brand-500 text-sm font-medium transition disabled:opacity-50"
          >
            {analyzing ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Brain className="w-4 h-4" />
            )}
            Analyze Comments
          </button>
        </div>
      </div>

      {/* Reddit URL input row */}
      <div className="flex items-center gap-2 mb-8">
        <div className="relative flex-1 max-w-xl">
          <Link className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
          <input
            type="text"
            value={redditUrl}
            onChange={(e) => setRedditUrl(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") handleScrapeUrl();
            }}
            placeholder="Paste a Reddit URL (post or subreddit)..."
            className="w-full bg-white/5 border border-white/10 rounded-lg pl-9 pr-3 py-2 text-sm text-white placeholder-white/30 focus:outline-none focus:border-brand-500 transition"
          />
        </div>
        <button
          onClick={handleScrapeUrl}
          disabled={scrapingUrl || !redditUrl.trim()}
          className="flex items-center gap-2 px-4 py-2 rounded-lg glass hover:bg-white/10 text-sm font-medium transition disabled:opacity-50"
        >
          {scrapingUrl ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <ExternalLink className="w-4 h-4" />
          )}
          Scrape URL
        </button>
      </div>

      {/* Stats Grid */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-8">
          <StatCard
            label="Opportunities"
            value={stats.total_opportunities}
            icon={Sparkles}
            color="brand"
          />
          <StatCard
            label="New this week"
            value={stats.new_this_week}
            icon={TrendingUp}
            color="green"
          />
          <StatCard
            label="Avg. Urgency"
            value={`${(stats.avg_urgency * 100).toFixed(0)}%`}
            icon={Zap}
            color="yellow"
          />
          <StatCard
            label="Avg. Sentiment"
            value={stats.avg_sentiment.toFixed(2)}
            icon={BarChart3}
            color={stats.avg_sentiment < 0 ? "red" : "green"}
          />
          <StatCard
            label="Comments Mined"
            value={stats.total_comments_scraped.toLocaleString()}
            icon={MessageSquare}
            color="brand"
          />
        </div>
      )}

      {/* Charts row */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
          <ScoreDistribution data={stats.score_distribution} />

          <div className="glass-card p-5">
            <h3 className="text-sm font-semibold text-white/60 mb-4">
              Top Categories
            </h3>
            <div className="space-y-2">
              {stats.top_categories.slice(0, 5).map((cat, i) => (
                <div key={i} className="flex items-center justify-between">
                  <span className="text-sm text-white/60 truncate">
                    {cat.name}
                  </span>
                  <span className="text-xs font-mono text-brand-300">
                    {cat.count}
                  </span>
                </div>
              ))}
              {stats.top_categories.length === 0 && (
                <p className="text-xs text-white/20">
                  No data yet — scrape & analyze first
                </p>
              )}
            </div>
          </div>

          <div className="glass-card p-5">
            <h3 className="text-sm font-semibold text-white/60 mb-4">
              Top Sources
            </h3>
            <div className="space-y-2">
              {stats.top_sources.slice(0, 5).map((src, i) => (
                <div key={i} className="flex items-center justify-between">
                  <span className="text-sm text-white/60 truncate">
                    {src.name}
                  </span>
                  <span className="text-xs font-mono text-brand-300">
                    {src.count} comments
                  </span>
                </div>
              ))}
              {stats.top_sources.length === 0 && (
                <p className="text-xs text-white/20">
                  No data yet — scrape & analyze first
                </p>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Sort & Opportunities */}
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-bold">
          Opportunities
          <span className="text-white/30 font-normal ml-2 text-sm">
            ({opportunities.length})
          </span>
        </h2>
        <select
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value)}
          className="bg-white/5 border border-white/10 rounded-lg px-3 py-1.5 text-sm text-white/60 focus:outline-none focus:border-brand-500"
        >
          <option value="total_score">Score (highest)</option>
          <option value="volume">Volume (most)</option>
          <option value="urgency_score">Urgency (highest)</option>
          <option value="created_at">Newest</option>
        </select>
      </div>

      {opportunities.length === 0 ? (
        <div className="glass-card p-12 text-center">
          <Sparkles className="w-10 h-10 text-brand-400 mx-auto mb-4 opacity-50" />
          <h3 className="text-lg font-semibold mb-2">No opportunities yet</h3>
          <p className="text-sm text-white/40 max-w-md mx-auto mb-6">
            Click <strong>Scrape Reddit</strong> to collect comments, then{" "}
            <strong>Analyze Comments</strong> to discover opportunities.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {opportunities.map((opp) => (
            <OpportunityCard
              key={opp.id}
              opp={opp}
              onClick={() => setSelected(opp)}
            />
          ))}
        </div>
      )}

      {/* Detail Modal */}
      {selected && (
        <OpportunityDetail
          opp={selected}
          onClose={() => setSelected(null)}
        />
      )}
    </div>
  );
}
