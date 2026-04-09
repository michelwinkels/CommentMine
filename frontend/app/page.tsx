"use client";

import Link from "next/link";
import {
  ArrowRight,
  BarChart3,
  Brain,
  CheckCircle2,
  Globe,
  MessageSquareMore,
  Search,
  Sparkles,
  TrendingUp,
  Zap,
} from "lucide-react";

const PRICING = [
  {
    name: "Explorer",
    price: "€99",
    period: "/mnd",
    description: "Voor Amazon FBA-sellers & niche-onderzoekers",
    features: [
      "Wekelijkse product gap reports",
      "3 niches monitoren",
      "Reddit + Amazon bronnen",
      "Email alerts",
      "CSV export",
    ],
    cta: "Start Exploring",
    popular: false,
  },
  {
    name: "Builder",
    price: "€149",
    period: "/mnd",
    description: "Voor indie hackers & startup founders",
    features: [
      "Alles in Explorer",
      "Onbeperkte niches",
      "Alle bronnen (incl. App Store, HN, PH)",
      "AI-validated SaaS-ideeën met bewijs",
      "Competitor weakness analysis",
      "Willingness-to-pay scores",
      "API access",
    ],
    cta: "Start Building",
    popular: true,
  },
  {
    name: "Enterprise",
    price: "€499",
    period: "/mnd",
    description: "Voor VC-analisten & productmanagers",
    features: [
      "Alles in Builder",
      "Custom sector feeds",
      "Real-time market signals",
      "White-label reports",
      "Dedicated account manager",
      "Custom integrations",
      "Priority support",
    ],
    cta: "Contact Sales",
    popular: false,
  },
];

const HOW_IT_WORKS = [
  {
    icon: Globe,
    title: "Mine",
    description:
      "AI scrapt continu duizenden Reddit-threads, Amazon reviews, app stores & forums.",
  },
  {
    icon: Brain,
    title: "Analyze",
    description:
      "NLP detecteert onvervulde wensen, frustraties en bereidheid om te betalen.",
  },
  {
    icon: Sparkles,
    title: "Score",
    description:
      "Elke opportunity krijgt een composite score op volume, urgentie, sentiment & WTP.",
  },
  {
    icon: TrendingUp,
    title: "Act",
    description:
      "Ontvang gevalideerde business cases met bewijs — klaar om op te bouwen.",
  },
];

const SOCIAL_PROOF = [
  {
    quote:
      "CommentMine vond in 2 weken een niche die ik in 6 maanden handmatig onderzoek niet had gevonden.",
    author: "Thomas K.",
    role: "Amazon FBA Seller",
  },
  {
    quote:
      "De willingness-to-pay data alleen al is het abonnement waard. Ik weet nu exact wat klanten willen betalen.",
    author: "Sarah M.",
    role: "SaaS Founder",
  },
  {
    quote:
      "Wij gebruiken het als signaal-feed voor onze dealflow. Voelt als een oneerlijk voordeel.",
    author: "Dennis V.",
    role: "VC Analyst",
  },
];

export default function LandingPage() {
  return (
    <div className="gradient-bg min-h-screen">
      {/* Nav */}
      <nav className="fixed top-0 w-full z-50 glass border-b border-white/5">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-500 to-gold-400 flex items-center justify-center">
              <Search className="w-4 h-4 text-white" />
            </div>
            <span className="text-lg font-bold">CommentMine</span>
          </div>
          <div className="hidden md:flex items-center gap-8 text-sm text-white/60">
            <a href="#how" className="hover:text-white transition">
              How it works
            </a>
            <a href="#pricing" className="hover:text-white transition">
              Pricing
            </a>
            <Link
              href="/dashboard"
              className="px-4 py-2 rounded-lg bg-brand-600 hover:bg-brand-500 text-white font-medium transition"
            >
              Dashboard →
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="pt-32 pb-20 px-6">
        <div className="max-w-5xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full glass text-sm text-brand-300 mb-8">
            <Zap className="w-3.5 h-3.5" />
            Millions of people are telling you what to build
          </div>

          <h1 className="text-5xl md:text-7xl font-black leading-tight tracking-tight mb-6">
            Market opportunities
            <br />
            <span className="gradient-text">hiding in plain sight</span>
          </h1>

          <p className="text-xl text-white/50 max-w-2xl mx-auto mb-10 leading-relaxed">
            AI die continu comments, reviews en forums analyseert om{" "}
            <span className="text-white/80">gevalideerde business opportunities</span>{" "}
            te vinden — met volume, urgentie en willingness-to-pay scores.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              href="/dashboard"
              className="group px-8 py-4 rounded-xl bg-gradient-to-r from-brand-600 to-brand-500 hover:from-brand-500 hover:to-brand-400 font-semibold text-lg transition-all glow"
            >
              Open Dashboard
              <ArrowRight className="inline ml-2 w-5 h-5 group-hover:translate-x-1 transition-transform" />
            </Link>
            <a
              href="#how"
              className="px-8 py-4 rounded-xl glass hover:bg-white/10 font-semibold text-lg transition"
            >
              Hoe werkt het?
            </a>
          </div>

          {/* Visual teaser */}
          <div className="mt-16 glass-card p-1 max-w-4xl mx-auto glow">
            <div className="rounded-xl bg-surface-900/80 p-6">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {[
                  {
                    score: 87,
                    title: "AI Invoice Reconciliation",
                    volume: "2.4k mentions",
                    wtp: "$30-80/mo",
                  },
                  {
                    score: 74,
                    title: "Neighborhood Skill Exchange",
                    volume: "890 mentions",
                    wtp: "Freemium",
                  },
                  {
                    score: 69,
                    title: "Pet Health Tracker + Vet AI",
                    volume: "1.2k mentions",
                    wtp: "$15-25/mo",
                  },
                ].map((item, i) => (
                  <div
                    key={i}
                    className="glass-card p-4 hover:bg-white/[0.06] transition-colors cursor-pointer"
                  >
                    <div className="flex items-center justify-between mb-3">
                      <span
                        className={`text-2xl font-bold ${
                          item.score >= 80
                            ? "text-green-400"
                            : item.score >= 60
                            ? "text-yellow-400"
                            : "text-orange-400"
                        }`}
                      >
                        {item.score}
                      </span>
                      <span className="text-xs text-brand-300 bg-brand-500/10 px-2 py-0.5 rounded-full">
                        SaaS
                      </span>
                    </div>
                    <h3 className="font-semibold text-sm mb-2">{item.title}</h3>
                    <div className="flex justify-between text-xs text-white/40">
                      <span>{item.volume}</span>
                      <span className="text-gold-400">{item.wtp}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How it Works */}
      <section id="how" className="py-24 px-6">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Van <span className="gradient-text">ruis</span> naar{" "}
              <span className="gradient-text">revenue</span>
            </h2>
            <p className="text-white/40 max-w-lg mx-auto">
              Vier stappen. Volledig geautomatiseerd. Van miljoenen comments
              naar gescoorde opportunities.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            {HOW_IT_WORKS.map((step, i) => (
              <div key={i} className="glass-card p-6 text-center group hover:bg-white/[0.06] transition">
                <div className="w-14 h-14 rounded-2xl bg-brand-500/10 flex items-center justify-center mx-auto mb-4 group-hover:bg-brand-500/20 transition">
                  <step.icon className="w-7 h-7 text-brand-400" />
                </div>
                <div className="text-xs text-brand-400 font-mono mb-2">
                  0{i + 1}
                </div>
                <h3 className="text-lg font-bold mb-2">{step.title}</h3>
                <p className="text-sm text-white/40 leading-relaxed">
                  {step.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-24 px-6 border-t border-white/5">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Wat je per opportunity krijgt
            </h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[
              {
                icon: MessageSquareMore,
                title: "Probleem in één zin",
                desc: "Helder geformuleerd onvervuld probleem, direct uit echte comments",
              },
              {
                icon: BarChart3,
                title: "Volume & Urgentie",
                desc: "Hoeveel mensen het noemen en hoe dringend ze het willen",
              },
              {
                icon: Search,
                title: "Concurrentie-analyse",
                desc: "Bestaande spelers en hun zwaktes — rechtstreeks uit klantklachten",
              },
              {
                icon: TrendingUp,
                title: "Willingness-to-Pay",
                desc: "Wat mensen letterlijk zeggen bereid te zijn om te betalen",
              },
              {
                icon: Sparkles,
                title: "Businessmodel advies",
                desc: "SaaS, marketplace, fysiek product of info-product — AI kiest de beste fit",
              },
              {
                icon: Brain,
                title: "Composite Score",
                desc: "Eén getal (0-100) dat volume, sentiment, urgentie en WTP combineert",
              },
            ].map((f, i) => (
              <div key={i} className="glass-card p-6 hover:bg-white/[0.06] transition">
                <f.icon className="w-6 h-6 text-brand-400 mb-3" />
                <h3 className="font-semibold mb-2">{f.title}</h3>
                <p className="text-sm text-white/40">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Social Proof */}
      <section className="py-24 px-6 border-t border-white/5">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Wat gebruikers zeggen
            </h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {SOCIAL_PROOF.map((t, i) => (
              <div key={i} className="glass-card p-6">
                <p className="text-white/70 mb-4 leading-relaxed italic">
                  &ldquo;{t.quote}&rdquo;
                </p>
                <div>
                  <div className="font-semibold text-sm">{t.author}</div>
                  <div className="text-xs text-white/40">{t.role}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="py-24 px-6 border-t border-white/5">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Investeer in <span className="gradient-text">marktinzicht</span>
            </h2>
            <p className="text-white/40">
              De data is gratis. Jij betaalt voor de interpretatie.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {PRICING.map((plan, i) => (
              <div
                key={i}
                className={`glass-card p-8 relative ${
                  plan.popular
                    ? "border-brand-500/30 glow"
                    : ""
                }`}
              >
                {plan.popular && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-4 py-1 rounded-full bg-gradient-to-r from-brand-500 to-gold-400 text-xs font-bold text-white">
                    Most Popular
                  </div>
                )}
                <h3 className="text-xl font-bold mb-1">{plan.name}</h3>
                <p className="text-xs text-white/40 mb-4">{plan.description}</p>
                <div className="mb-6">
                  <span className="text-4xl font-black">{plan.price}</span>
                  <span className="text-white/40">{plan.period}</span>
                </div>
                <ul className="space-y-3 mb-8">
                  {plan.features.map((f, j) => (
                    <li key={j} className="flex items-start gap-2 text-sm text-white/60">
                      <CheckCircle2 className="w-4 h-4 text-brand-400 mt-0.5 shrink-0" />
                      {f}
                    </li>
                  ))}
                </ul>
                <button
                  className={`w-full py-3 rounded-xl font-semibold transition ${
                    plan.popular
                      ? "bg-gradient-to-r from-brand-600 to-brand-500 hover:from-brand-500 hover:to-brand-400"
                      : "glass hover:bg-white/10"
                  }`}
                >
                  {plan.cta}
                </button>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-24 px-6 border-t border-white/5">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="text-3xl md:text-5xl font-black mb-6">
            De markt <span className="gradient-text">praat al</span>.
            <br />
            Ben jij aan het luisteren?
          </h2>
          <p className="text-white/40 mb-10 text-lg">
            Elke dag worden duizenden business ideas gratis weggegeven in
            comments. CommentMine vangt ze op.
          </p>
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 px-10 py-4 rounded-xl bg-gradient-to-r from-brand-600 to-brand-500 hover:from-brand-500 hover:to-brand-400 font-bold text-lg transition-all glow"
          >
            Start nu — Open Dashboard
            <ArrowRight className="w-5 h-5" />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-6 border-t border-white/5 text-center text-xs text-white/20">
        © 2026 CommentMine. De markt spreekt — wij luisteren.
      </footer>
    </div>
  );
}
