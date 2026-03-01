# AI Weekly — Daily AI Tool Discovery + Deep Reviews

**Project ID:** aiweekly  
**Date:** 2026-02-28  
**Source:** Operator request (hybrid model)  
**Platform:** Web

---

## Problem Statement

**Pain:** Developers and tech professionals are drowning in AI tool noise. Reddit and Twitter announce 20-30 new tools daily, but:
- 90% are vaporware, wrappers, or broken
- No one has time to test them all
- Existing newsletters just aggregate links (no validation)
- "Is this worth using?" remains unanswered

**Evidence:**
- Rundown AI has 2M subscribers but just aggregates links
- Reddit r/MachineLearning: "Too noisy, too many hype merchants" (recurring complaint)
- Developers spend 10-30 min/week scrolling for tools, find 1-2 useful ones

---

## Solution: AI Weekly

**Tagline:** "We test AI tools so you don't have to. Daily rankings + deep reviews."

### Core Value Proposition

**Two-tier coverage model:**

**Tier 1: Daily Rankings (20-30 tools/day)**
- Red/Yellow/Green traffic light system
- 🔴 **Red (Skip):** Broken, vaporware, or not worth time
- 🟡 **Yellow (Maybe):** Works but limited use cases or high friction
- 🟢 **Green (Recommended):** Solid tool, worth trying

**Tier 2: Deep Reviews (5 tools/day)**
- Wirecutter-level 1,500-word evaluations
- 13-section framework (installation, use cases, benchmarks, competitors, gotchas)
- Hands-on testing by AI agent (30-40 min per tool)
- Definitive answer: "Should you use this?"

**Delivery:**
- Daily email newsletter
- Web archive (searchable by category, rating, date)
- $10/mo subscription for full access

---

## User Flow

### Free Tier (Newsletter Signup)

1. **Daily email (7 AM):**
   - Subject: "AI Weekly — Feb 28: 23 tools tested, 5 green lights"
   - **Quick Scan Section:**
     - 🟢 **Green (7 tools):** Name + one-sentence take
     - 🟡 **Yellow (11 tools):** Name + one-sentence limitation
     - 🔴 **Red (5 tools):** Name + why we skipped
   - **Deep Dive Preview:** Headlines for 5 deep reviews (Premium only)
   - CTA: "Unlock deep reviews → $10/mo"

2. **Web archive (free):**
   - Browse all daily rankings (traffic lights visible)
   - See deep review headlines (content locked behind paywall)

### Premium Tier ($10/mo)

1. **Daily email (7 AM):**
   - Same quick scan section (free)
   - **5 Deep Reviews (full access):**
     - Tool 1: LocalGPT — 1,500 words (installation, testing, verdict)
     - Tool 2-5: Full evaluations
   - Reading time: 15-20 minutes

2. **Web archive (premium):**
   - Full access to 150+ deep reviews (searchable)
   - Filter by category (CLI tools, APIs, models, web apps)
   - Export to Notion/Obsidian

3. **Bonus features:**
   - Early access (6 AM, 1 hour before free tier)
   - Request tool review (submit suggestions)
   - Discord community access

---

## Technical Architecture

### Data Pipeline

**1. Discovery Agent (Reddit + Twitter Scraping)**
- Reddit: JSON endpoints + third-party scraper ($100-200/mo)
- Twitter: Apify scraper ($100-200/mo)
- Target subreddits: r/MachineLearning, r/LocalLLaMA, r/OpenAI, r/Singularity
- Target Twitter accounts: @OpenAI, @AnthropicAI, @GoogleDeepMind, researcher accounts
- Frequency: Every 1 hour
- Output: 20-30 tool candidates/day

**2. Scoring Agent (Filter to Top 10-15)**
- Engagement velocity (upvotes/hr, retweets/hr)
- Author credibility (karma, verified, post history)
- Innovation markers (GitHub repo, demo link, benchmarks)
- Deduplication (same tool on Reddit + Twitter)
- Output: Top 10-15 tools for testing

**3. Testing Agent (Automated Hands-On Testing)**
- **Quick test (5 min):** All 10-15 tools get basic validation
  - Install attempt
  - Run hello-world example
  - Capture errors
  - Output: Red/Yellow/Green rating + one-sentence take

- **Deep test (30-40 min):** Top 5 tools get full evaluation
  - 13-section framework (installation timeline, 5+ use cases, benchmarks, competitors)
  - Generate 1,500-word report
  - Output: Deep review markdown

**4. Human Editorial (30-45 min/day)**
- Review all 10-15 quick ratings (verify Red/Yellow/Green assignments)
- Review top 5 deep reports (add context, refine verdict)
- Write newsletter intro (2-3 sentences: "Today we tested X tools in Y category...")
- Approve for publish

**5. Newsletter Generation & Delivery**
- Assemble daily email (quick scan + deep reviews)
- Send via Resend API (10K emails/month free, then $20/mo)
- Publish to web archive (Next.js + Supabase)

### Tech Stack

**Backend:**
- **Scraping:** Python + Apify integrations
- **Testing Agent:** Python + Docker (ephemeral VMs for tool testing)
- **Agent Monitoring:** Maxim AI or Braintrust ($50-100/mo)
- **Database:** Supabase (Postgres: tools table, reviews table, ratings table)

**Frontend (Web Archive):**
- **Framework:** Next.js 15 + TypeScript
- **Styling:** Tailwind CSS + shadcn/ui
- **Authentication:** Supabase Auth (email/password)
- **Payments:** Stripe (subscriptions, $10/mo)
- **Search:** Supabase full-text search (across reviews)

**Newsletter:**
- **Platform:** Resend (email API, better deliverability than SendGrid)
- **Templates:** React Email (type-safe email templates)

**Hosting:**
- **Frontend:** Vercel
- **Backend (scraping/testing):** Railway or Render ($25-50/mo)
- **Database:** Supabase (free tier → $25/mo at scale)

---

## Core Features (MVP)

### 1. Daily Tool Scraping
- Reddit JSON scraper (target subreddits)
- Twitter Apify scraper (target accounts)
- Deduplication (same tool across sources)
- Store in `tools` table (name, URL, source, discovered_at)

### 2. Automated Testing Pipeline
- Testing agent spawns Docker container per tool
- Quick test: Install + hello-world (5 min limit)
- Rating logic:
  - 🔴 Red: Install failed OR errors during basic use
  - 🟡 Yellow: Works but friction (slow, complex setup, limited)
  - 🟢 Green: Smooth install + solid basic use
- Store rating in `ratings` table

### 3. Deep Review System
- Select top 5 tools (by engagement + green rating)
- Testing agent runs 13-section evaluation
- Generate markdown report (1,500 words)
- Store in `reviews` table (tool_id, content_markdown, published_at)

### 4. Newsletter Composition
- **Quick Scan Section:** Fetch today's ratings, group by Red/Yellow/Green
- **Deep Reviews Section:** Fetch today's 5 deep reviews
- **Template:** React Email component
- **Preview mode:** Operator reviews before 7 AM send

### 5. Web Archive
- **Homepage:** Latest daily edition (traffic lights + deep review headlines)
- **Archive:** Browse past editions by date
- **Tool detail page:** Full deep review (Premium only)
- **Search:** Filter by category, rating, date range

### 6. Paywall & Subscriptions
- **Free tier:** See traffic lights + deep review headlines
- **Premium ($10/mo or $80/yr):** Full deep reviews + early access + export
- **Stripe integration:** Checkout flow, manage subscription
- **Paywall UI:** Modal on deep review pages ("Unlock this review + 150 more")

### 7. Email Delivery
- **Scheduled send:** 7 AM ET daily (6 AM for Premium early access)
- **Segments:** Free list, Premium list
- **Unsubscribe:** One-click unsubscribe link
- **Analytics:** Open rate, click rate (Resend dashboard)

---

## User Stories (MVP Scope)

**Epic 1: Discovery & Scraping (8 stories)**
1. Scrape Reddit (JSON endpoints for target subreddits)
2. Scrape Twitter (Apify integration for target accounts)
3. Deduplicate tools (same tool on Reddit + Twitter)
4. Store discovered tools (database: name, URL, source, timestamp)
5. Schedule scraper (runs every 1 hour)
6. Score tools (engagement velocity, author credibility)
7. Select top 10-15 for testing (filtering algorithm)
8. Admin dashboard (view discovered tools, manually add/remove)

**Epic 2: Automated Testing (10 stories)**
9. Testing agent: Spawn Docker container
10. Testing agent: Quick test (install + hello-world, 5 min limit)
11. Testing agent: Rating logic (Red/Yellow/Green based on results)
12. Testing agent: Deep test (13-section evaluation, 30-40 min)
13. Testing agent: Generate markdown report (1,500 words structured)
14. Store ratings (database: tool_id, rating, one_sentence_take)
15. Store reviews (database: tool_id, content_markdown, published_at)
16. Testing queue UI (view pending tests, retry failed)
17. Manual override (operator can change rating)
18. Export test logs (debugging failed tests)

**Epic 3: Newsletter Composition (6 stories)**
19. Daily edition builder (fetch ratings + reviews for today)
20. Quick scan section (group by Red/Yellow/Green, render list)
21. Deep review section (fetch top 5 reviews, render full content)
22. Newsletter template (React Email component)
23. Preview mode (operator reviews before send)
24. Approve & schedule (operator clicks "Send at 7 AM")

**Epic 4: Email Delivery (5 stories)**
25. Resend integration (API setup, domain verification)
26. Segment management (Free list, Premium list)
27. Scheduled send (7 AM for free, 6 AM for premium)
28. Unsubscribe flow (one-click unsubscribe page)
29. Email analytics (open rate, click rate dashboard)

**Epic 5: Web Archive (8 stories)**
30. Homepage (latest daily edition)
31. Archive page (browse past editions by date)
32. Tool detail page (full deep review, paywall for free users)
33. Search/filter (by category, rating, date range)
34. Navigation (header with logo, search bar, login button)
35. Footer (links, social, unsubscribe)
36. Mobile responsive (all pages work on phone)
37. SEO optimization (meta tags, sitemap, robots.txt)

**Epic 6: Authentication & Paywall (7 stories)**
38. Signup/login (email/password via Supabase Auth)
39. User profile (manage subscription, email preferences)
40. Paywall modal (on deep review pages for free users)
41. Pricing page (Free vs Premium comparison)
42. Checkout flow (Stripe integration, $10/mo or $80/yr)
43. Manage subscription (cancel, update payment method)
44. Premium badge (visual indicator for logged-in premium users)

**Epic 7: Admin Dashboard (4 stories)**
45. Tool queue (view discovered tools, approve/reject)
46. Review editor (edit deep reviews before publish)
47. Newsletter composer (drag-drop sections, preview)
48. Analytics dashboard (subscribers, revenue, churn, open rates)

---

## Story Count: **48 stories**

**Estimated timeline:** 48 stories × 2.5h avg = 120 hours = **15 days**

---

## Business Model

### Revenue Model

**Free Tier:**
- Daily email with traffic light ratings
- Deep review headlines (content locked)
- Web archive browsing (paywall on deep reviews)

**Premium: $10/mo or $80/yr**
- Full deep reviews (5/day = 150+/month)
- Early access (6 AM vs 7 AM)
- Search & export (Notion, Obsidian)
- Discord community
- Request tool reviews

### Revenue Projections

**Target Market:** 25M developers + tech professionals in US

**Funnel:**
- 50,000 free subscribers Year 1
- 5% convert to Premium → 2,500 paid users
- **Year 1:** 2,500 × $100/yr avg = **$250K ARR**

**Year 2:**
- 150,000 free subscribers
- 7% convert (better onboarding) → 10,500 paid
- **Year 2:** 10,500 × $100 = **$1.05M ARR**

**Year 3:**
- 400,000 free subscribers
- 10% convert → 40,000 paid
- **Year 3:** 40,000 × $100 = **$4M ARR**

### Cost Structure

**Infrastructure (Monthly):**
- Scraping: $100-200 (Apify, third-party APIs)
- Testing VMs: $100-150 (Docker containers, ephemeral)
- Agent monitoring: $50-100 (Maxim AI)
- Hosting: $50 (Vercel + Railway)
- Database: $25 (Supabase)
- Email: $20-50 (Resend, based on volume)
- **Total:** $345-575/mo

**Gross Margin:** 95%+ (software scales, infrastructure fixed)

---

## Differentiation

### vs Rundown AI / Superhuman
- **They:** Just aggregate links
- **We:** Test tools + assign ratings + deep reviews

### vs TLDR AI
- **They:** Research paper summaries (no tool testing)
- **We:** Hands-on tool validation

### vs Manual tool hunting
- **You:** Spend 30 min scrolling Reddit/Twitter, find 1-2 tools
- **We:** We test 20-30 tools/day, surface the best 5-7

---

## Growth Strategy

### Launch Channels

**Week 1: Reddit + Twitter + Product Hunt**
- Post on r/MachineLearning, r/LocalLLaMA: "We built an AI tool newsletter with automated testing"
- Tweet example deep review (thread format)
- Product Hunt launch: "AI Weekly — We test AI tools so you don't have to"

**Week 2-4: SEO**
- Deep reviews rank for "[tool name] review" keywords
- 5 reviews/day = 150 SEO pages/month
- Target long-tail: "Is LocalGPT worth using?", "LocalGPT vs ChatGPT"

**Month 2+: Referral Program**
- Give Premium users 1 free month for 3 referrals who subscribe
- Viral loop: "My friend recommended AI Weekly"

---

## Success Metrics

**Month 1:**
- 1,000 free subscribers
- 50 Premium subscribers ($500 MRR)
- 30%+ open rate

**Month 3:**
- 5,000 free subscribers
- 250 Premium subscribers ($2,500 MRR)
- 150+ deep reviews published (SEO library)

**Month 6:**
- 15,000 free subscribers
- 750 Premium subscribers ($7,500 MRR)
- Featured in Hacker News or tech media

**Month 12:**
- 50,000 free subscribers
- 2,500 Premium subscribers ($25K MRR = $300K ARR)
- Established as go-to source for AI tool validation

---

## Timeline

**Week 1-2:** Discovery + scraping (Reddit, Twitter, deduplication)  
**Week 3:** Testing agent (quick test + rating logic)  
**Week 4:** Deep review system (13-section framework)  
**Week 5-6:** Web archive (homepage, tool pages, search)  
**Week 7:** Newsletter composition + email delivery (Resend)  
**Week 8:** Paywall + Stripe integration  
**Week 9:** Admin dashboard  
**Week 10:** Polish + TestFlight  
**Week 11:** Launch prep (landing page, social, Product Hunt)  
**Week 12:** PUBLIC LAUNCH

**Launch Date:** May 21, 2026 (12 weeks from now)

---

## Key Risks

**1. Testing agent accuracy**
- Risk: Red/Yellow/Green ratings are wrong → lose trust
- Mitigation: Human editorial review of all ratings, publish test logs

**2. Reddit/Twitter API changes**
- Risk: Scraping breaks, lose discovery pipeline
- Mitigation: Multi-source strategy (add Hacker News, GitHub Trending)

**3. Low conversion to Premium**
- Risk: Free tier satisfies users, don't upgrade
- Mitigation: Make deep reviews clearly valuable, limit free tier to headlines only

**4. Content production bottleneck**
- Risk: 5 deep reviews/day is labor-intensive
- Mitigation: Testing agent automates 90%, human adds 10% polish

---

## Why This Will Work

✅ **Clear pain:** Developers waste hours scrolling for AI tools  
✅ **Unique validation:** No competitor tests tools hands-on  
✅ **Dual value:** Quick scan (free) + deep reviews (paid)  
✅ **SEO moat:** 150+ deep reviews = traffic + authority  
✅ **Daily habit:** Newsletter = consistent engagement  
✅ **Automation-friendly:** Testing agent does heavy lifting

---

**Ready for BMAD Factory build. Target launch: May 21, 2026.**
