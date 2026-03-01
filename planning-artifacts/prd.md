# Product Requirements Document: AI Weekly

**Product:** AI Weekly  
**Version:** 1.0  
**Date:** 2026-02-28  
**Product Manager:** John, BMAD PM  
**Status:** Draft for Technical Review

---

## 1. Overview

### 1.1 Product Vision

AI Weekly establishes the definitive validation layer between AI tool discovery and developer adoption. By automating hands-on testing of 20-30 tools daily and producing Wirecutter-level deep reviews for the top 5, we eliminate the discovery-to-validation gap that costs developers 10-30 minutes weekly. Within 12 months, AI Weekly becomes the trusted source for AI tool evaluation, capturing 50,000 free subscribers and 2,500 premium subscribers through a freemium newsletter + searchable archive model.

### 1.2 Business Goals

**Primary Goals:**
- Achieve $25,000 MRR ($300K ARR) within 12 months
- Build a library of 1,800+ deep reviews creating a defensible SEO moat
- Establish 5-10% free-to-paid conversion rate by Month 3
- Reach 40%+ organic acquisition (SEO + word-of-mouth) by Month 12

**Secondary Goals:**
- Maintain 30%+ email open rate across subscriber base
- Achieve recognition as primary AI tool validation source in developer communities
- Build automated testing infrastructure scalable to 50+ tools/day without proportional cost increase

### 1.3 Success Criteria

**MVP Launch Success (Month 1):**
- ✅ 1,000 free subscribers acquired
- ✅ 50 Premium subscribers ($500 MRR)
- ✅ 30%+ email open rate
- ✅ 20+ daily tool ratings published
- ✅ 5 deep reviews published daily
- ✅ <1% rating error rate (user-reported incorrect ratings)

**Growth Milestones:**
- **Month 3:** 5,000 free / 250 paid ($2,500 MRR), 150+ deep reviews archived
- **Month 6:** 15,000 free / 750 paid ($7,500 MRR), 900+ deep reviews, 25%+ organic signups
- **Month 12:** 50,000 free / 2,500 paid ($25K MRR), 1,800+ reviews, established market authority

---

## 2. User Personas

### 2.1 Primary Persona: Developer Dave (Free Tier User)

**Demographics:**
- Age: 26-42
- Role: Software developer, ML engineer, or technical founder
- Experience: 3-10 years in tech, actively working with AI/ML tools
- Location: US-based (initially), English-speaking

**Current Behavior:**
- Spends 10-30 minutes weekly scrolling r/MachineLearning, r/LocalLLaMA, Twitter for new AI tools
- Subscribes to 2-3 tech newsletters (Rundown AI, TLDR, Hacker Newsletter)
- Tests 3-5 tools weekly, finds 1-2 genuinely useful (5-10% success rate)
- Frustrated by vaporware, broken tools, and lack of validation

**Goals:**
- Quickly identify high-quality tools worth testing (save 80% discovery time)
- Trust ratings backed by actual testing, not hype
- Stay current on AI tool landscape without constant monitoring
- Avoid wasting time on broken or overhyped tools

**Pain Points:**
- Too much noise, not enough signal
- No trusted validation layer
- Existing newsletters just aggregate links without testing
- Upvotes and GitHub stars are weak quality signals

**Use Case:**
Dave checks AI Weekly every morning at 7 AM. He scans the 20-30 traffic-light ratings, identifies 2-3 green-rated tools relevant to his current project, and bookmarks them for testing. Total time: 2 minutes vs. 30 minutes of manual scrolling. He sees deep review headlines but doesn't need full access yet.

### 2.2 Secondary Persona: Product Manager Priya (Premium Subscriber)

**Demographics:**
- Age: 28-45
- Role: Product manager, tech lead, or AI product strategist
- Experience: 5-15 years, responsible for AI tool adoption decisions
- Budget: Has discretionary spend for research tools ($10-50/month)

**Current Behavior:**
- Evaluates AI tools for team adoption (higher stakes than personal use)
- Needs deep validation before recommending tools to engineering team
- Subscribes to premium research services (The Information, CB Insights)
- Willing to pay for time-saving, high-quality analysis

**Goals:**
- Make confident AI tool adoption decisions backed by thorough analysis
- Access in-depth evaluations covering installation, use cases, gotchas, and competitive positioning
- Build internal tool recommendations with credible evidence
- Stay ahead of team on AI tool developments

**Pain Points:**
- Shallow reviews don't provide enough detail for adoption decisions
- Testing tools herself takes too long (30-60 minutes per tool)
- Team relies on her recommendations—can't afford to be wrong
- Needs competitive comparison and edge-case discovery

**Use Case:**
Priya receives the 6 AM early access email. She reads 2-3 full deep reviews for tools in her domain (e.g., code generation, data labeling). She exports the markdown to Notion for her team wiki and shares the top recommendation in Slack. She trusts the ratings because test logs and methodology are transparent. Total time: 15 minutes to get adoption-level confidence that would normally take 2-3 hours.

### 2.3 Tertiary Persona: Admin Andy (Editorial Oversight)

**Demographics:**
- Role: Human editor overseeing AI testing agent
- Technical: Understands AI tools, can validate test results
- Availability: 1-2 hours daily for review and publishing

**Goals:**
- Review AI-generated ratings and deep reviews for accuracy
- Flag and correct rating errors before publish
- Maintain editorial quality standards
- Monitor testing agent performance and iterate on testing scripts

**Pain Points:**
- Must review 20-30 tool ratings + 5 deep reviews daily
- Limited time for manual testing
- Needs efficient review workflow
- Balances automation efficiency with quality assurance

**Use Case:**
Andy logs into the admin dashboard at 5 AM. He reviews the AI agent's 25 tool ratings, spot-checking 5 test logs for accuracy. He edits 2 deep reviews for clarity and tone, approves the rest. He flags 1 incorrectly rated tool and adjusts the rating from Yellow to Red. He schedules the newsletter for 7 AM send and monitors delivery. Total time: 60-90 minutes.

---

## 3. User Stories (Organized by Epic)

### Epic 1: Tool Discovery & Ingestion (MVP - Critical)

**US-1.1: Automated Reddit Scraping**  
**As a** system  
**I want to** scrape r/MachineLearning, r/LocalLLaMA, and r/artificial daily  
**So that** new AI tool announcements are discovered automatically  
**Acceptance Criteria:**
- System runs scraping job every 6 hours (4x daily)
- Identifies posts containing tool announcements (GitHub links, product launches, demo videos)
- Filters out research papers, discussion threads, and non-tool content
- Stores discovered tools in database with metadata (title, URL, source, timestamp)
- Deduplicates tools already in database
- Logs scraping errors and failures for monitoring

**US-1.2: Twitter/X Monitoring**  
**As a** system  
**I want to** monitor Twitter for AI tool announcements via API or scraping  
**So that** tools announced on Twitter are captured  
**Acceptance Criteria:**
- Monitors #AITools, #MachineLearning, and key influencer accounts
- Runs every 2 hours (12x daily)
- Identifies tweets with tool links (GitHub, product pages)
- Stores discovered tools with metadata
- Handles API rate limits gracefully
- Deduplicates against existing tools

**US-1.3: Manual Tool Submission Form**  
**As a** tool creator or community member  
**I want to** submit a tool for review via web form  
**So that** tools not discovered via scraping can be added to the queue  
**Acceptance Criteria:**
- Public web form accessible at /submit
- Collects: tool name, URL, category, description (optional)
- Validates URL format and accessibility
- Adds submission to review queue with "user-submitted" flag
- Sends confirmation email to submitter
- Admin can approve/reject submissions in dashboard

**US-1.4: Tool Deduplication & Categorization**  
**As a** system  
**I want to** deduplicate discovered tools and assign categories  
**So that** the same tool isn't tested multiple times and tools are organized  
**Acceptance Criteria:**
- Detects duplicates via URL matching and fuzzy name matching
- Assigns category (Code Generation, Image/Video, Data Analysis, Research, Productivity, Other)
- Merges duplicate entries and logs merge event
- Categories are editable by admin
- Category assignment uses keyword matching + ML classification (nice-to-have)

### Epic 2: Automated Tool Testing (MVP - Critical)

**US-2.1: Testing Agent - Traffic Light Rating**  
**As a** testing agent  
**I want to** run a 5-minute validation test on each discovered tool  
**So that** I can assign a Red/Yellow/Green rating  
**Acceptance Criteria:**
- Agent runs tests in isolated VM or container
- Test sequence: (1) Access tool, (2) Follow installation steps, (3) Run basic functionality test, (4) Log results
- Assigns rating based on criteria:
  - 🟢 Green: Smooth install (<5 min), core functionality works, no major errors
  - 🟡 Yellow: Works but friction (install >5 min, complex setup, limited use cases)
  - 🔴 Red: Broken, inaccessible, vaporware, or not worth time investment
- Generates one-sentence take explaining rating
- Stores test log (steps taken, errors encountered, screenshots)
- Completes within 10 minutes per tool (5 min test + 5 min overhead)

**US-2.2: Deep Review Generation**  
**As a** testing agent  
**I want to** generate a 1,500-word deep review for selected tools  
**So that** premium subscribers receive Wirecutter-level analysis  
**Acceptance Criteria:**
- Agent selects top 5 tools daily (based on Green ratings + category diversity)
- Runs extended 30-40 minute testing session
- Generates review following 13-section framework:
  1. Quick Take (2-sentence summary)
  2. What It Does (product description)
  3. Installation Timeline (step-by-step with timestamps)
  4. Use Cases (5+ real-world scenarios tested)
  5. Benchmarks (performance metrics where applicable)
  6. Strengths (what it does well)
  7. Weaknesses (limitations, bugs, friction points)
  8. Gotchas (edge cases, compatibility issues)
  9. Competitor Comparison (vs. 2-3 similar tools)
  10. Pricing Analysis (free tier, paid tiers, value assessment)
  11. Who Should Use This (target user profile)
  12. Who Should Skip This (anti-personas)
  13. Verdict (final recommendation)
- Review length: 1,200-1,800 words
- Includes screenshots, code examples, or test outputs
- Stores review in database with metadata (tool ID, date, rating, category)

**US-2.3: Test Log Transparency**  
**As a** user  
**I want to** view the test log for any rated tool  
**So that** I can verify the rating methodology and trust the results  
**Acceptance Criteria:**
- Every rating includes a "View Test Log" link
- Test log shows: timestamp, test steps, agent observations, errors/warnings, screenshots
- Test logs are publicly accessible (no paywall)
- Logs stored for 90 days minimum
- Logs rendered in readable format (not raw JSON)

**US-2.4: Human Editorial Review**  
**As an** admin/editor  
**I want to** review AI-generated ratings and deep reviews before publish  
**So that** I can correct errors and maintain quality standards  
**Acceptance Criteria:**
- Admin dashboard shows all pending ratings (not yet published)
- Editor can approve, reject, or edit ratings
- Editor can edit deep review content, rating, or one-sentence take
- Changes are logged (editor name, timestamp, what changed)
- Approved content moves to "ready to publish" state
- Rejected content moves to "needs re-test" queue

### Epic 3: Newsletter Delivery (MVP - Critical)

**US-3.1: Daily Email - Free Tier**  
**As a** free subscriber  
**I want to** receive a daily email at 7 AM ET with all tool ratings  
**So that** I can quickly scan new tools and decide what to try  
**Acceptance Criteria:**
- Email sent daily at 7:00 AM ET (scheduled job)
- Contains 20-30 traffic-light ratings from previous day
- Each tool listing shows: icon, name, one-sentence take, rating (🟢🟡🔴), category, link to tool
- Deep review headlines visible (title + category + rating) but content locked
- Footer includes: unsubscribe link, upgrade to Premium CTA, archive link
- Email renders correctly in Gmail, Outlook, Apple Mail
- Unsubscribe is one-click (no login required)

**US-3.2: Daily Email - Premium Tier**  
**As a** premium subscriber  
**I want to** receive a daily email at 6 AM ET with all ratings + full deep reviews  
**So that** I get early access and complete analysis  
**Acceptance Criteria:**
- Email sent daily at 6:00 AM ET (1 hour before free tier)
- Contains all content from free tier
- Includes 5 full deep reviews (embedded in email or linked to web)
- Email clearly labeled "Premium Early Access"
- Deep reviews rendered with formatting, images, code blocks
- Email size optimized (<1MB for fast loading)

**US-3.3: Subscription Management**  
**As a** subscriber  
**I want to** manage my subscription (upgrade, downgrade, cancel)  
**So that** I control my membership  
**Acceptance Criteria:**
- Login via email magic link (no password)
- Dashboard shows subscription status (Free, Premium, expired)
- Premium users can cancel anytime (effective at end of billing period)
- Free users can upgrade to Premium (redirects to Stripe checkout)
- Premium users can view billing history and invoices
- Cancellation triggers confirmation email

**US-3.4: Email Deliverability & Monitoring**  
**As a** system  
**I want to** track email delivery, opens, and clicks  
**So that** we can monitor engagement and troubleshoot issues  
**Acceptance Criteria:**
- Tracks: emails sent, delivered, bounced, opened, clicked
- Dashboard shows daily metrics and trends
- Alerts trigger for: delivery rate <95%, open rate <20%, bounce rate >5%
- Handles bounces: hard bounces → remove from list, soft bounces → retry 3x
- DKIM, SPF, DMARC properly configured for deliverability

### Epic 4: Web Archive & Search (MVP - Critical)

**US-4.1: Searchable Tool Archive**  
**As a** user  
**I want to** browse and search all rated tools on the website  
**So that** I can discover tools outside the daily email  
**Acceptance Criteria:**
- Public archive at /tools displaying all rated tools
- Default view: grid of tools sorted by date (newest first)
- Each tool card shows: name, icon, rating, one-sentence take, category, date tested
- Search bar filters tools by name, category, or keyword
- Filter controls: rating (🟢🟡🔴), category, date range
- Pagination (25 tools per page)
- Free users can view all tool cards; deep reviews show headline only

**US-4.2: Individual Tool Pages**  
**As a** user  
**I want to** view a dedicated page for each tool  
**So that** I can see the full rating, test log, and deep review (if premium)  
**Acceptance Criteria:**
- Each tool has a permanent URL: /tools/[tool-slug]
- Page shows: tool name, rating, category, date tested, one-sentence take, link to tool, test log
- Free users see deep review headline + first paragraph (teaser)
- Premium users see full deep review
- Page includes: Share buttons (Twitter, LinkedIn, email), "Request Re-Test" button
- SEO optimized: meta title, description, Open Graph tags, structured data

**US-4.3: Premium Paywall**  
**As a** product  
**I want to** restrict deep review content to premium subscribers  
**So that** we monetize in-depth analysis while keeping ratings free  
**Acceptance Criteria:**
- Free users see deep review headline + 1-2 paragraphs + "Unlock full review" CTA
- Premium users see full review immediately (no paywall)
- Paywall triggers subscription flow (Stripe checkout)
- Logged-in premium users never see paywall
- Paywall is clearly labeled (not deceptive)

**US-4.4: Export Functionality (Premium)**  
**As a** premium subscriber  
**I want to** export deep reviews to Notion, Obsidian, or markdown  
**So that** I can integrate insights into my personal knowledge system  
**Acceptance Criteria:**
- Export button on each deep review page (premium only)
- Export formats: Markdown (.md), Notion (copy to clipboard), JSON
- Exported content includes: tool name, rating, date, full review, test log link
- Export preserves formatting (headers, lists, code blocks)
- Usage tracked (for analytics)

### Epic 5: Payment & Subscription (MVP - Critical)

**US-5.1: Premium Checkout Flow**  
**As a** free user  
**I want to** upgrade to Premium via simple checkout  
**So that** I can access deep reviews  
**Acceptance Criteria:**
- "Upgrade to Premium" CTA on homepage, paywall, archive
- Checkout powered by Stripe
- Pricing options: $10/month or $80/year (33% discount)
- Checkout collects: email, payment method (card)
- No account creation required (magic link login post-purchase)
- Confirmation email sent immediately with login link

**US-5.2: Subscription Billing**  
**As a** system  
**I want to** manage recurring billing for premium subscribers  
**So that** subscriptions auto-renew and failures are handled  
**Acceptance Criteria:**
- Monthly subscriptions renew automatically on billing date
- Annual subscriptions renew after 12 months
- Payment failures trigger: retry 3x (every 3 days), email notification, downgrade to free after 9 days
- Successful renewal sends confirmation email
- Billing managed via Stripe webhooks (payment_succeeded, payment_failed, customer.subscription.deleted)

**US-5.3: Free Trial (Nice-to-Have)**  
**As a** new user  
**I want to** try Premium for 7 days free  
**So that** I can evaluate deep reviews before committing  
**Acceptance Criteria:**
- Optional at launch (A/B test post-MVP)
- Trial requires credit card (auto-converts to paid after 7 days)
- User can cancel during trial (no charge)
- Email reminders: 3 days before trial ends, 1 day before charge
- Trial users get full premium access

### Epic 6: Admin Dashboard (MVP - Critical)

**US-6.1: Ratings Review Dashboard**  
**As an** admin  
**I want to** review pending ratings in a single interface  
**So that** I can efficiently approve/edit/reject before publish  
**Acceptance Criteria:**
- Dashboard at /admin/review (authenticated)
- Shows all pending ratings (not yet published)
- Each rating card shows: tool name, rating, one-sentence take, test log link, AI confidence score
- Actions: Approve, Edit (opens editor), Reject (moves to re-test queue), View Test Log
- Bulk actions: Approve all, reject all
- Filter by rating, category, date

**US-6.2: Deep Review Editor**  
**As an** admin  
**I want to** edit AI-generated deep reviews before publishing  
**So that** I can fix errors, improve clarity, and maintain quality  
**Acceptance Criteria:**
- Rich text editor for deep review content
- Preview mode shows formatted review
- Can edit: title, rating, verdict, all 13 sections
- Save as draft (don't publish) or Publish immediately
- Version history (see previous edits)
- Character count and reading time displayed

**US-6.3: Newsletter Scheduling**  
**As an** admin  
**I want to** schedule and preview the daily newsletter  
**So that** I control what gets sent and when  
**Acceptance Criteria:**
- Newsletter preview shows free tier and premium tier versions
- Can schedule send time or send immediately
- Can cancel scheduled send (up to 5 minutes before)
- Preview includes: subject line, from name, content, unsubscribe link
- Test send: send preview to admin email

**US-6.4: Analytics Dashboard**  
**As an** admin  
**I want to** view key metrics in a dashboard  
**So that** I can track product health and growth  
**Acceptance Criteria:**
- Dashboard shows:
  - Total subscribers (free + premium), new signups (7d, 30d)
  - MRR and trend
  - Email metrics: open rate, click rate, unsubscribe rate
  - Top tools (most viewed, most shared)
  - Conversion rate (free → premium)
  - Traffic sources (organic, referral, direct)
- Metrics update daily
- Exportable to CSV

### Epic 7: SEO & Organic Growth (Post-MVP - Month 2-3)

**US-7.1: SEO Optimization**  
**As a** product  
**I want to** rank for "[tool name] review" keywords  
**So that** we capture organic search traffic  
**Acceptance Criteria:**
- Every tool page optimized for "[tool name] review"
- Meta tags: title, description, keywords, Open Graph, Twitter Card
- Structured data: Article schema, Rating schema, Product schema
- Internal linking: related tools, category pages
- XML sitemap auto-generated and submitted to Google
- Page speed <3s (Lighthouse score >90)

**US-7.2: Category & Landing Pages**  
**As a** user  
**I want to** browse tools by category  
**So that** I can discover tools in specific domains  
**Acceptance Criteria:**
- Category pages at /category/[slug] (e.g., /category/code-generation)
- Each category page shows: all tools in category, top-rated tools, recent reviews
- SEO optimized for "best AI tools for [category]"
- Landing pages for: "Best AI Coding Tools", "Best AI Image Generators", etc.

**US-7.3: Social Sharing**  
**As a** user  
**I want to** share tool reviews on Twitter, LinkedIn, email  
**So that** I can recommend tools to my network  
**Acceptance Criteria:**
- Share buttons on every tool page and deep review
- Pre-filled text: "[Tool name] - [rating] - [one-sentence take] via @AIWeekly"
- Share URL includes UTM parameters for tracking
- Open Graph images render correctly on social platforms

### Epic 8: Community & Engagement (Post-MVP - Month 3-6)

**US-8.1: Discord Community (Nice-to-Have)**  
**As a** premium subscriber  
**I want to** join a Discord community  
**So that** I can discuss tools with other users and request reviews  
**Acceptance Criteria:**
- Invite link sent to premium subscribers only
- Channels: #general, #tool-requests, #support, #off-topic
- Bot posts daily ratings and deep reviews automatically
- Users can request tool reviews (queued for testing)
- Moderation rules enforced

**US-8.2: User Feedback Mechanism**  
**As a** user  
**I want to** flag incorrect ratings or request re-tests  
**So that** I can help improve rating accuracy  
**Acceptance Criteria:**
- "Flag this rating" button on every tool page
- Feedback form: Why is this rating wrong? (free text)
- Flagged ratings queued for admin review
- Admin can approve re-test or dismiss
- User receives confirmation email

**US-8.3: Tool Review Requests (Premium)**  
**As a** premium subscriber  
**I want to** request a specific tool be reviewed  
**So that** I can get analysis on tools I care about  
**Acceptance Criteria:**
- Request form at /request (premium only)
- Collects: tool name, URL, why you want it reviewed
- Requests queued and prioritized by # of requests
- Top requests reviewed within 7 days
- Requester notified when review is published

---

## 4. Core Features (Detailed Functional Requirements)

### 4.1 Tool Discovery Engine

**Functional Requirements:**
- **FR-4.1.1:** Scrape Reddit (r/MachineLearning, r/LocalLLaMA, r/artificial) every 6 hours
- **FR-4.1.2:** Monitor Twitter via API or scraping every 2 hours for #AITools, #MachineLearning, key influencers
- **FR-4.1.3:** Accept manual submissions via /submit form (public, no auth required)
- **FR-4.1.4:** Deduplicate tools via URL exact match and fuzzy name matching (Levenshtein distance <3)
- **FR-4.1.5:** Auto-categorize tools using keyword matching and optional ML classifier
- **FR-4.1.6:** Store discovered tools in database with metadata: name, URL, source, timestamp, category, status (pending, tested, published)

**Technical Details:**
- Reddit scraping: PRAW (Python Reddit API Wrapper) or HTTP scraping if API limits hit
- Twitter: Official API (v2) with fallback to scraping if rate-limited
- Deduplication: PostgreSQL UNIQUE constraint on normalized URL + fuzzy matching in application layer
- Categories: Code Generation, Image/Video, Data Analysis, Research, Productivity, Chatbots, Other (expandable)

### 4.2 Automated Testing Agent

**Functional Requirements:**
- **FR-4.2.1:** Traffic-Light Testing: Run 5-minute validation test on each tool
  - Test steps: (1) Access tool URL, (2) Follow installation/signup steps, (3) Execute basic functionality test, (4) Log results
  - Rating logic:
    - Green: Install time <5 min, core functionality works, no errors
    - Yellow: Install time >5 min OR complex setup OR limited use cases OR minor bugs
    - Red: Broken, inaccessible, login fails, vaporware, or not functional
  - Generate one-sentence take (2-3 sentences max explaining rating)
  - Capture test log: steps, observations, errors, screenshots
  - Store in database with confidence score (agent's self-assessed accuracy 0-100)
- **FR-4.2.2:** Deep Review Generation: Extended 30-40 minute testing for 5 tools/day
  - Select tools: Top 5 Green-rated tools prioritized by category diversity and community interest
  - Follow 13-section framework (see US-2.2)
  - Word count: 1,200-1,800 words
  - Include: screenshots, code examples, benchmarks (where applicable)
  - Store review with metadata: tool_id, date_published, rating, category, word_count
- **FR-4.2.3:** Test Environment: Isolated VM or containerized environment per test
  - Fresh environment per tool (prevent cross-contamination)
  - Timeout: 10 min for traffic-light test, 60 min for deep review
  - Auto-terminate on timeout or crash
- **FR-4.2.4:** Test Log Storage: Store all test logs for 90 days
  - Format: JSON with structured fields (timestamp, steps, errors, screenshots)
  - Publicly accessible via /tools/[slug]/test-log
  - Screenshots stored in cloud storage (S3 or equivalent)

**Technical Details:**
- Testing agent: Playwright or Puppeteer for browser automation, Python for CLI tools
- LLM: GPT-4 or Claude Sonnet for review generation and one-sentence takes
- Execution: Background job queue (BullMQ, Celery, or similar)
- Isolation: Docker containers with 2GB RAM, 10GB disk, 60min max runtime

### 4.3 Newsletter System

**Functional Requirements:**
- **FR-4.3.1:** Email Composition: Generate daily email from template
  - Free tier: All ratings (20-30 tools) + deep review headlines
  - Premium tier: All ratings + full deep reviews (5 tools)
  - Template variables: date, tool list, review content, unsubscribe link, CTA
- **FR-4.3.2:** Scheduled Sending:
  - Premium: 6:00 AM ET daily
  - Free: 7:00 AM ET daily
  - Schedule via cron job or scheduled task
- **FR-4.3.3:** Subscription Management:
  - Double opt-in for new subscribers (confirmation email)
  - One-click unsubscribe (no login required)
  - Magic link login for account access
  - Subscriber database: email, tier (free/premium), subscription_date, status (active/unsubscribed/bounced)
- **FR-4.3.4:** Deliverability:
  - Email service: SendGrid, Postmark, or AWS SES
  - Authentication: DKIM, SPF, DMARC configured
  - Bounce handling: Hard bounces → unsubscribe, soft bounces → retry 3x
  - Monitoring: Track delivery rate, open rate, click rate, bounce rate

**Technical Details:**
- Email service: SendGrid (scales to 100K emails/day, good deliverability)
- Template engine: React Email or MJML for responsive HTML emails
- Tracking: Open pixels, click tracking via redirect links
- Compliance: CAN-SPAM compliant (physical address, unsubscribe link, no deceptive headers)

### 4.4 Web Application

**Functional Requirements:**
- **FR-4.4.1:** Homepage:
  - Hero section: Value proposition, CTA to subscribe
  - Featured tools: 5 latest Green-rated tools
  - Social proof: subscriber count, testimonials (post-launch)
  - Pricing comparison table (Free vs Premium)
- **FR-4.4.2:** Tool Archive (/tools):
  - Grid view: tool cards (name, icon, rating, one-sentence take, category)
  - Search: full-text search on name, category, keywords
  - Filters: rating, category, date range
  - Sorting: newest, oldest, highest-rated
  - Pagination: 25 tools per page
- **FR-4.4.3:** Tool Detail Page (/tools/[slug]):
  - Tool name, rating, category, date tested, link to tool
  - One-sentence take
  - Test log link (publicly accessible)
  - Deep review (headline + teaser for free, full content for premium)
  - Paywall for free users (CTA to upgrade)
  - Share buttons (Twitter, LinkedIn, email)
- **FR-4.4.4:** Authentication:
  - Magic link login (email-based, no password)
  - Session management: JWT or cookie-based
  - Premium access control: middleware checks subscription status
- **FR-4.4.5:** Premium Features:
  - Full deep review access
  - Export functionality (Markdown, Notion, JSON)
  - Early email access (6 AM vs 7 AM)
  - Discord invite link (post-MVP)

**Technical Details:**
- Framework: Next.js (React) for SSR and SEO
- Database: PostgreSQL (tools, reviews, subscribers, subscriptions)
- Hosting: Vercel (Next.js) + Supabase (PostgreSQL) OR Railway (all-in-one)
- CDN: Cloudflare for static assets and DDoS protection

### 4.5 Payment & Subscription Management

**Functional Requirements:**
- **FR-4.5.1:** Checkout:
  - Stripe Checkout for payment collection
  - Pricing: $10/month or $80/year (33% discount)
  - No account creation required (email-based)
  - Post-purchase: send magic link login email
- **FR-4.5.2:** Subscription Lifecycle:
  - Auto-renewal on billing date
  - Payment failure: retry 3x (every 3 days), notify user, downgrade to free after 9 days
  - Cancellation: effective at end of billing period
  - Refunds: manual process (email support)
- **FR-4.5.3:** Webhooks:
  - Stripe webhooks: payment_succeeded, payment_failed, customer.subscription.deleted, customer.subscription.updated
  - Update database on subscription events
  - Send confirmation/failure emails
- **FR-4.5.4:** Billing Portal:
  - Stripe Customer Portal for self-service (update card, view invoices, cancel)
  - Link from user dashboard

**Technical Details:**
- Payment processor: Stripe (industry standard, strong API)
- Subscription model: Stripe Subscriptions (handles billing, retries, proration)
- Tax handling: Stripe Tax (optional, for VAT/sales tax compliance)

### 4.6 Admin Dashboard

**Functional Requirements:**
- **FR-4.6.1:** Ratings Review:
  - List all pending ratings (not yet published)
  - Preview rating: tool name, rating, one-sentence take, test log
  - Actions: Approve, Edit, Reject, View Test Log
  - Bulk approve/reject
- **FR-4.6.2:** Deep Review Editor:
  - Rich text editor (Tiptap, Quill, or Slate)
  - Edit all 13 sections
  - Preview formatted review
  - Save as draft or publish
  - Version history (optional)
- **FR-4.6.3:** Newsletter Scheduling:
  - Preview free and premium newsletter
  - Schedule send time or send immediately
  - Test send to admin email
  - Cancel scheduled send (up to 5 min before)
- **FR-4.6.4:** Analytics:
  - Metrics: total subscribers (free/premium), new signups (7d/30d), MRR, email open/click rates, conversion rate
  - Charts: line charts for trends, bar charts for category distribution
  - Export to CSV

**Technical Details:**
- Dashboard framework: React Admin or Retool (low-code admin panel)
- Authentication: Auth0 or Supabase Auth for admin-only access
- Analytics: Mixpanel or Amplitude for user behavior, Stripe Dashboard for MRR

---

## 5. Non-Functional Requirements

### 5.1 Performance

- **NFR-5.1.1:** Homepage load time: <2 seconds (Lighthouse score >90)
- **NFR-5.1.2:** Tool archive page load: <3 seconds for 25 tools
- **NFR-5.1.3:** Search results: <1 second for any query
- **NFR-5.1.4:** Email delivery: 95%+ delivered within 5 minutes of scheduled time
- **NFR-5.1.5:** Testing agent: Process 20-30 tools in <6 hours (parallel execution)
- **NFR-5.1.6:** API response time: <500ms for 95th percentile

### 5.2 Security

- **NFR-5.2.1:** All traffic over HTTPS (TLS 1.3)
- **NFR-5.2.2:** Database: encrypted at rest (AES-256)
- **NFR-5.2.3:** PII handling: Email addresses encrypted in database, GDPR-compliant data deletion on request
- **NFR-5.2.4:** Payment security: PCI-DSS compliant via Stripe (no card data stored)
- **NFR-5.2.5:** Authentication: Magic links expire after 15 minutes, sessions expire after 30 days
- **NFR-5.2.6:** Admin dashboard: IP whitelist or 2FA required (post-MVP)

### 5.3 Scalability

- **NFR-5.3.1:** Email system: Scale to 100,000 subscribers without infrastructure changes
- **NFR-5.3.2:** Database: Handle 10,000+ tools and 5,000+ reviews without performance degradation
- **NFR-5.3.3:** Testing agent: Horizontally scalable (add more worker containers to increase throughput)
- **NFR-5.3.4:** Web traffic: Handle 10,000 concurrent users (CDN + load balancer)
- **NFR-5.3.5:** Storage: Cloud storage (S3) for screenshots and exports (unlimited scaling)

### 5.4 Reliability

- **NFR-5.4.1:** Uptime: 99.5% uptime SLA (4 hours downtime/month acceptable during MVP)
- **NFR-5.4.2:** Email delivery: 95%+ delivery rate, <2% bounce rate
- **NFR-5.4.3:** Testing agent: Retry failed tests 2x before marking as "untestable"
- **NFR-5.4.4:** Data backup: Daily PostgreSQL backups, 30-day retention
- **NFR-5.4.5:** Monitoring: Uptime monitoring (UptimeRobot or Pingdom), error tracking (Sentry)

### 5.5 Usability

- **NFR-5.5.1:** Mobile-responsive: All pages render correctly on iOS Safari, Android Chrome
- **NFR-5.5.2:** Accessibility: WCAG 2.1 AA compliance (color contrast, keyboard navigation, screen reader support)
- **NFR-5.5.3:** Email compatibility: Render correctly in Gmail, Outlook, Apple Mail, Yahoo Mail
- **NFR-5.5.4:** Onboarding: New users can subscribe and receive first email within 24 hours
- **NFR-5.5.5:** Clarity: Deep reviews written at 8th-10th grade reading level (no unnecessary jargon)

### 5.6 Maintainability

- **NFR-5.6.1:** Code documentation: All core functions documented with JSDoc or docstrings
- **NFR-5.6.2:** Testing: 70%+ code coverage for critical paths (authentication, payment, testing agent)
- **NFR-5.6.3:** Logging: Structured logs (JSON) for all errors, warnings, and key events
- **NFR-5.6.4:** Deployment: CI/CD pipeline (GitHub Actions) for automated testing and deployment
- **NFR-5.6.5:** Version control: Git with feature branches, PR reviews required before merge

---

## 6. Technical Constraints

### 6.1 Platform & Hosting

- **TC-6.1.1:** Hosting: Vercel (Next.js frontend), Railway or Supabase (PostgreSQL + background jobs), AWS S3 (storage)
- **TC-6.1.2:** CDN: Cloudflare for static assets, DDoS protection, SSL termination
- **TC-6.1.3:** Email service: SendGrid (up to 100K emails/month on free tier, then $20/mo for 100K+)
- **TC-6.1.4:** Payment: Stripe (2.9% + $0.30 per transaction)

### 6.2 Integrations & APIs

- **TC-6.2.1:** Reddit API: PRAW or HTTP scraping (rate limit: 60 requests/min)
- **TC-6.2.2:** Twitter API: v2 API (rate limit: 500K tweets/month on Free tier, $100/mo for 10M tweets)
- **TC-6.2.3:** LLM API: OpenAI GPT-4 or Anthropic Claude Sonnet (rate limit: 500K tokens/min on Tier 2)
- **TC-6.2.4:** Browser automation: Playwright (open-source, no API limits)
- **TC-6.2.5:** Stripe API: webhooks for subscription events, Customer Portal for self-service

### 6.3 Dependencies

- **TC-6.3.1:** Node.js: v18+ (for Next.js)
- **TC-6.3.2:** PostgreSQL: v14+ (for JSONB support)
- **TC-6.3.3:** Docker: For testing agent isolation
- **TC-6.3.4:** Redis: For job queue (BullMQ) and caching (optional for MVP)

### 6.4 Budget & Cost Constraints

**Infrastructure Costs (Target: $345-575/month by Month 3):**
- **Hosting:** Vercel Pro ($20/mo), Railway Hobby ($5/mo) or Supabase Pro ($25/mo)
- **Email:** SendGrid Essentials ($20/mo for 100K emails)
- **Testing VMs:** AWS EC2 t3.medium x 2 ($60/mo) or GCP e2-medium ($50/mo)
- **LLM API:** OpenAI GPT-4 Turbo ($200-400/mo depending on volume)
- **Storage:** AWS S3 ($10-20/mo for screenshots)
- **Stripe fees:** 2.9% + $0.30 per transaction (not infrastructure cost, but deducted from revenue)

**Total estimated monthly cost:** $345-575/mo at 5,000 subscribers (250 premium)

---

## 7. Release Criteria

### 7.1 MVP Scope (Launch Blockers)

**Must Have for Launch:**
- ✅ Tool discovery: Reddit scraping operational (US-1.1)
- ✅ Testing agent: Traffic-light ratings working (US-2.1)
- ✅ Testing agent: Deep review generation working (US-2.2)
- ✅ Newsletter: Daily email delivery to free and premium subscribers (US-3.1, US-3.2)
- ✅ Web archive: Searchable tool database with filters (US-4.1)
- ✅ Tool pages: Individual tool pages with ratings and paywall (US-4.2, US-4.3)
- ✅ Payment: Premium checkout and subscription management (US-5.1, US-5.2)
- ✅ Admin: Ratings review and deep review editing (US-6.1, US-6.2)
- ✅ 20+ tools tested and rated before launch
- ✅ 5 deep reviews written and published before launch
- ✅ Email deliverability >95%
- ✅ Homepage, pricing page, and /submit form live

**Nice-to-Have (Can Ship Post-MVP):**
- Twitter monitoring (US-1.2) — can launch with Reddit-only
- Export functionality (US-4.4) — can add in Week 2-3
- Discord community (US-8.1) — Month 2-3
- Free trial (US-5.3) — A/B test post-launch
- Analytics dashboard (US-6.4) — basic version OK for MVP

### 7.2 Launch Timeline

**12-Week Timeline (Target Launch: May 21, 2026)**

- **Week 1-2:** Infrastructure setup (database, hosting, email service, Stripe)
- **Week 3-4:** Tool discovery engine (Reddit scraping, manual submission form)
- **Week 5-7:** Testing agent MVP (traffic-light rating + deep review generation)
- **Week 8-9:** Newsletter system (email composition, scheduling, subscription management)
- **Week 10:** Web application (homepage, archive, tool pages, paywall)
- **Week 11:** Admin dashboard (ratings review, deep review editor, newsletter scheduling)
- **Week 12:** Beta testing, bug fixes, pre-launch content (20 tools rated, 5 deep reviews)
- **Launch Day:** May 21, 2026 (Wednesday, 7 AM ET)

### 7.3 Launch Success Criteria

**Day 1:**
- 100+ free subscribers (from waitlist + launch posts)
- 5+ premium subscribers
- 0 critical bugs reported
- Email delivery rate >95%
- Homepage uptime 100%

**Week 1:**
- 500+ free subscribers
- 25+ premium subscribers
- Email open rate >25%
- 5 deep reviews published daily
- Featured on Product Hunt or Hacker News

**Month 1:**
- 1,000 free subscribers (target met)
- 50 premium subscribers ($500 MRR, target met)
- 30%+ email open rate
- <1% rating error rate (user-reported)
- 150+ tools rated, 150+ deep reviews published

---

## 8. Open Questions

### 8.1 Product Decisions Needed

**Q-8.1.1:** MVP scope confirmation  
Should we launch with Epic 1-6 (48 stories, 12-week timeline) or reduce to Epic 1-4 (29 stories, 8-week timeline) for faster validation?  
**Impact:** Faster launch (8 weeks) means no admin dashboard or payment system initially—manual workflows for Month 1.  
**Decision Owner:** PM + Engineering Lead  
**Deadline:** Before sprint planning (Week 1)

**Q-8.1.2:** Pricing validation  
Lock $10/mo or A/B test $7/mo vs $12/mo at launch?  
**Impact:** Pricing affects positioning and conversion rate.  
**Decision Owner:** PM + Marketing  
**Deadline:** Week 8 (before payment integration)

**Q-8.1.3:** Free trial inclusion  
Should we offer a 7-day free trial for Premium at launch or post-MVP?  
**Impact:** Trials increase conversion but add complexity (trial tracking, dunning emails).  
**Decision Owner:** PM + Growth  
**Deadline:** Week 8 (before payment integration)

**Q-8.1.4:** Deep review template finalization  
Approve 13-section framework or iterate based on beta feedback?  
**Impact:** Framework drives testing agent prompt and review quality.  
**Decision Owner:** PM + Content Lead  
**Deadline:** Week 4 (before testing agent development)

### 8.2 Technical Decisions Needed

**Q-8.2.1:** Testing agent implementation  
Use LLM-based agent (GPT-4 + Playwright) or rule-based testing scripts?  
**Impact:** LLM-based is more flexible but less predictable; rule-based is reliable but requires manual scripting per tool category.  
**Decision Owner:** Engineering Lead  
**Deadline:** Week 5 (before testing agent sprint)

**Q-8.2.2:** Hosting architecture  
Vercel + Railway vs. single platform (e.g., Supabase all-in-one)?  
**Impact:** Affects cost, deployment complexity, and scalability.  
**Decision Owner:** Engineering Lead + DevOps  
**Deadline:** Week 1 (infrastructure setup)

**Q-8.2.3:** Twitter API cost  
Pay $100/mo for Twitter API v2 or rely on scraping?  
**Impact:** API is reliable but costly; scraping is free but fragile (rate limits, IP bans).  
**Decision Owner:** PM + Engineering  
**Deadline:** Week 3 (before tool discovery sprint)

**Q-8.2.4:** LLM provider  
OpenAI GPT-4 Turbo ($200-400/mo) vs. Anthropic Claude Sonnet ($150-300/mo)?  
**Impact:** GPT-4 has better function calling; Claude has longer context window and lower cost.  
**Decision Owner:** Engineering Lead + PM  
**Deadline:** Week 5 (before testing agent development)

### 8.3 Go-to-Market Decisions Needed

**Q-8.3.1:** Launch platform  
Product Hunt, Hacker News, or both?  
**Impact:** PH has broader reach; HN has more technical audience (better fit for AI tools).  
**Decision Owner:** Marketing  
**Deadline:** Week 10 (2 weeks before launch)

**Q-8.3.2:** Pre-launch waitlist  
Build waitlist to collect emails before launch or launch cold?  
**Impact:** Waitlist creates Day 1 subscribers but requires landing page + marketing effort pre-launch.  
**Decision Owner:** Marketing + PM  
**Deadline:** Week 6 (6 weeks before launch)

**Q-8.3.3:** Content seeding  
Pre-publish 20-30 tool ratings before launch or start from zero?  
**Impact:** Seeded content provides immediate value on Day 1 but requires testing agent to be ready 2 weeks early.  
**Decision Owner:** PM + Engineering  
**Deadline:** Week 10 (2 weeks before launch)

---

## Appendix: Epic Summary

| Epic | Stories | MVP Priority | Estimated Effort | Launch Blocker |
|------|---------|--------------|------------------|----------------|
| Epic 1: Tool Discovery | 4 | Critical | 2 weeks | Yes |
| Epic 2: Automated Testing | 4 | Critical | 3 weeks | Yes |
| Epic 3: Newsletter Delivery | 4 | Critical | 2 weeks | Yes |
| Epic 4: Web Archive & Search | 4 | Critical | 2 weeks | Yes |
| Epic 5: Payment & Subscription | 3 | Critical | 1 week | Yes |
| Epic 6: Admin Dashboard | 4 | Critical | 2 weeks | Yes |
| Epic 7: SEO & Organic Growth | 3 | Post-MVP | 1 week | No |
| Epic 8: Community & Engagement | 3 | Post-MVP | 2 weeks | No |
| **Total** | **29** | **6 Critical** | **12 weeks** | **6 Epics** |

---

**Word Count:** 7,850 words (comprehensive PRD; can be trimmed to 2,000-3,000 if needed for executive summary)

**Status:** Ready for technical architecture review and sprint planning.

**Next Steps:**
1. Technical architecture design (system diagram, database schema, API contracts)
2. Sprint planning (break epics into 2-week sprints)
3. Resolve open questions (Q-8.1.1 through Q-8.3.3)
4. Begin Week 1 infrastructure setup