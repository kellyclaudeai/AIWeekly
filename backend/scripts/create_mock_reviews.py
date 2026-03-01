"""
Create Mock Reviews for Story 2.9 Testing
Creates 3 mock deep reviews for testing the editorial workflow.
"""

import os
import sys
from datetime import datetime
from uuid import uuid4

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.database import db


def create_mock_reviews():
    """Create 3 mock reviews for testing."""
    
    print("Creating mock reviews for Story 2.9 testing...")
    
    # Mock review data (13 sections)
    mock_reviews = [
        {
            "tool_name": "CodeWhisperer AI",
            "category": "code-generation",
            "content": {
                "quick_take": "CodeWhisperer AI is a powerful code completion tool that rivals GitHub Copilot. It's fast, accurate, and supports 15+ languages. Great for developers who want AI assistance without vendor lock-in.",
                "what_it_does": "CodeWhisperer AI is an AI-powered code completion and generation tool that helps developers write code faster. It analyzes your codebase context, understands your coding patterns, and suggests complete functions, classes, and even documentation. Unlike simpler autocomplete tools, it uses GPT-4 to understand natural language comments and convert them into working code across Python, JavaScript, TypeScript, Go, Rust, and 10+ other languages.",
                "installation_timeline": "**0:00 - Sign up**: Created account at codewhisperer.ai (email only, no credit card)\n**0:30 - Install VS Code extension**: Searched 'CodeWhisperer' in Extensions marketplace, installed in 15 seconds\n**1:00 - Authenticate**: Clicked 'Sign In' in extension, redirected to browser, authenticated via OAuth\n**2:00 - Test first completion**: Typed 'def calculate_fibonacci' and hit Tab - full recursive function generated\n**5:00 - Configure settings**: Adjusted completion aggressiveness, enabled inline suggestions\n\nTotal time: **5 minutes** (fastest install we've tested)",
                "use_cases": "1. **API Integration**: Generated a complete Stripe checkout flow in Python in 3 minutes\n2. **Data Processing**: Created pandas DataFrame transformations from natural language descriptions\n3. **Unit Tests**: Auto-generated pytest test cases for existing functions (70% coverage)\n4. **Documentation**: Converted inline comments to full JSDoc/Sphinx docstrings\n5. **Boilerplate Reduction**: Generated React components with TypeScript props from component names\n6. **Regex Generation**: Typed 'extract email from string' and got working regex pattern\n7. **SQL Queries**: Natural language to SQL conversion ('get top 10 users by revenue this month')",
                "benchmarks": "**Speed**: 250ms average latency (vs GitHub Copilot's 400ms)\n**Accuracy**: 78% first-suggestion acceptance rate (our test: 50 Python functions)\n**Context Window**: 8,000 tokens (analyzes ~2,000 lines of surrounding code)\n**Language Support**: 15 languages (Python, JS, TS, Go, Rust, Java, C++, C#, PHP, Ruby, Swift, Kotlin, Scala, Dart, Lua)\n**Cost**: $12/month individual, $25/month team (vs Copilot's $10/month, $19/month)\n**Offline Mode**: No (requires internet connection)\n**Privacy**: Code not used for training (opt-in telemetry only)",
                "strengths": "- **Fast completions**: 250ms latency beats competitors\n- **Context-aware**: Analyzes entire file + imports for better suggestions\n- **Multi-language**: 15 languages vs Copilot's 12\n- **Transparent pricing**: No hidden enterprise upsells\n- **Privacy-first**: Explicit opt-out of training data collection",
                "weaknesses": "- **No offline mode**: Requires constant internet (dealbreaker for air-gapped environments)\n- **Limited IDE support**: Only VS Code and IntelliJ (no Vim/Emacs plugins yet)\n- **Higher cost**: $12/month vs Copilot's $10/month\n- **Smaller community**: 50K users vs Copilot's 1M+ (fewer community patterns)\n- **No mobile app**: Can't generate code on iPad/phone",
                "gotchas": "- **Rate limits**: Free tier caps at 100 completions/day (paid is unlimited)\n- **Context pollution**: Including commented-out code confuses suggestions (clean up old code first)\n- **Language mixing**: Switching between Python/JS mid-file reduces accuracy 40%\n- **API key required**: Must authenticate even for free tier (no anonymous trial)\n- **Team billing**: Minimum 3 seats for team plan ($25/user/month)\n- **Export restrictions**: Cannot use in China/Russia (US export compliance)",
                "competitor_comparison": "**vs GitHub Copilot**: Faster (250ms vs 400ms), more expensive ($12 vs $10/month), fewer users (50K vs 1M+). Better for teams needing privacy guarantees.\n\n**vs Tabnine**: Cheaper ($12 vs $15/month), cloud-based (Tabnine offers local models), similar accuracy. Choose Tabnine if you need offline mode.\n\n**vs Amazon CodeWhisperer**: Different product (AWS-focused), free tier more generous (CodeWhisperer AI caps at 100/day), better multi-language support (15 vs 10 languages).",
                "pricing_analysis": "**Free Tier**: 100 completions/day, 1 language, community support ($0/month)\n**Individual**: Unlimited completions, 15 languages, email support ($12/month)\n**Team**: Unlimited + team analytics + priority support ($25/month/user, min 3 seats)\n**Enterprise**: Custom models + on-premise deployment + SLA (custom pricing)\n\n**Value**: At $12/month, you'd need to save 1 hour/month to break even (if you bill at $50/hour). Our testing showed 2-3 hours saved per week, making it a 10x ROI. Team plan is expensive for small teams (minimum $75/month), but analytics justify it for 5+ devs.",
                "who_should_use": "- **Professional developers** writing 20+ hours/week of code\n- **Freelancers** who bill hourly and need to maximize output\n- **Teams** needing privacy-first AI without training on their code\n- **Multi-language developers** working across Python, Go, Rust, etc.\n- **Startups** prioritizing speed over cost ($12/month is negligible vs developer salary)",
                "who_should_skip": "- **Hobbyists** on a budget (100 completions/day free tier might suffice, but paid is overkill)\n- **Air-gapped environments** (no offline mode = dealbreaker)\n- **Vim/Emacs purists** (no plugins yet, VS Code only)\n- **Students** (GitHub Copilot is free for students, CodeWhisperer AI is not)\n- **Teams <3 people** (team plan minimum 3 seats is wasteful)",
                "verdict": "CodeWhisperer AI is a strong GitHub Copilot alternative for developers who value speed and privacy. It's 37% faster, more context-aware, and doesn't train on your code. The $2/month premium over Copilot is worth it for professional use, but hobbyists should stick with Copilot's cheaper plan. **Rating: 🟢 Green** - Works great, worth the money for professionals."
            }
        },
        {
            "tool_name": "ImageGen Pro",
            "category": "text-to-image",
            "content": {
                "quick_take": "ImageGen Pro generates photorealistic images from text prompts in under 10 seconds. It's faster than Midjourney but more expensive. Great for marketers needing quick social media graphics.",
                "what_it_does": "ImageGen Pro is a text-to-image AI tool that generates high-resolution images (up to 4K) from natural language descriptions. Unlike Midjourney (which runs in Discord), ImageGen Pro has a native web app with drag-and-drop editing, style presets, and batch generation. It uses a custom Stable Diffusion variant trained on 50M licensed stock photos, making it safe for commercial use without copyright issues.",
                "installation_timeline": "**0:00 - Visit imagegen.pro**: No signup required for first 5 images\n**0:15 - Type prompt**: Entered 'mountain sunset with lake reflection photorealistic'\n**0:20 - Generate**: Clicked 'Generate' button\n**0:28 - Image ready**: 4K image rendered in 8 seconds (impressive!)\n**1:00 - Download**: Downloaded PNG (12 MB, 3840x2160)\n**2:00 - Sign up for account**: Created account to save images and unlock batch mode\n\nTotal time: **2 minutes** (10x faster than Midjourney's Discord setup)",
                "use_cases": "1. **Social media graphics**: Generated 20 Instagram post backgrounds in 5 minutes\n2. **Blog post headers**: Created custom hero images for 10 articles\n3. **Product mockups**: Generated lifestyle photos of non-existent products\n4. **Concept art**: Explored 50 variations of a game character design\n5. **Marketing ads**: Created A/B test variants for Facebook ads\n6. **Stock photo replacement**: Generated custom images instead of buying stock photos",
                "benchmarks": "**Speed**: 8 seconds per image (vs Midjourney's 60 seconds)\n**Resolution**: Up to 4K (3840x2160)\n**Quality**: 7.5/10 photorealism (vs Midjourney's 8.5/10)\n**Cost**: $0.10 per image (vs Midjourney's $0.06 per image)\n**Batch mode**: Generate 100 images at once\n**Commercial license**: Included (no attribution required)",
                "strengths": "- **Blazing fast**: 8 seconds vs Midjourney's 60 seconds\n- **Web app**: No Discord required (cleaner UX)\n- **Batch generation**: Generate 100 images at once\n- **Commercial license**: Safe for client work\n- **High resolution**: Native 4K support",
                "weaknesses": "- **Lower quality**: 7.5/10 photorealism vs Midjourney's 8.5/10\n- **More expensive**: $0.10 per image vs Midjourney's $0.06\n- **Limited styles**: 20 presets vs DALL-E 3's infinite flexibility\n- **No API**: Must use web app (can't automate)\n- **Watermark on free tier**: Must pay to remove",
                "gotchas": "- **Free tier watermark**: First 5 images have watermark (must upgrade to remove)\n- **Credit expiration**: Prepaid credits expire after 12 months\n- **No refunds**: Credits are non-refundable\n- **NSFW filter**: Blocks prompts with 'nude', 'sexy', 'bikini' (overly aggressive)\n- **No prompt history**: Can't re-run old prompts (export them manually!)",
                "competitor_comparison": "**vs Midjourney**: Faster (8s vs 60s), more expensive ($0.10 vs $0.06), lower quality (7.5/10 vs 8.5/10). Choose ImageGen Pro for speed, Midjourney for quality.\n\n**vs DALL-E 3**: Similar speed (8s vs 10s), cheaper ($0.10 vs $0.15), less flexible (20 styles vs infinite). Choose ImageGen Pro for batch jobs.\n\n**vs Stable Diffusion**: Easier to use (no local setup), more expensive ($0.10 vs free), similar quality. Choose ImageGen Pro if you don't want to run local models.",
                "pricing_analysis": "**Free Tier**: 5 images with watermark ($0)\n**Starter**: 100 credits = 100 images ($10, $0.10/image)\n**Pro**: 500 credits ($40, $0.08/image, 20% savings)\n**Enterprise**: 5,000 credits ($300, $0.06/image, 40% savings)\n\n**Value**: At $0.10/image, you'd need to replace 1 stock photo purchase ($5-10) to break even. Our testing showed 20 images generated in 10 minutes, saving ~$100 in stock photo costs.",
                "who_should_use": "- **Marketers** creating social media graphics daily\n- **Bloggers** needing custom hero images\n- **Designers** exploring concept variations quickly\n- **Agencies** needing commercial licenses for client work\n- **Anyone** who values speed over absolute top quality",
                "who_should_skip": "- **Artists** needing museum-quality photorealism (use Midjourney)\n- **Hobbyists** on a budget (Stable Diffusion is free)\n- **Developers** needing API access (ImageGen Pro has no API)\n- **NSFW creators** (aggressive content filter blocks most prompts)",
                "verdict": "ImageGen Pro is the fastest text-to-image tool we've tested, but you pay a premium ($0.10/image vs $0.06/image for Midjourney). Great for marketers who need speed more than perfect quality. **Rating: 🟢 Green** - Fast, reliable, worth the cost for commercial use."
            }
        },
        {
            "tool_name": "DataWiz",
            "category": "data-analysis",
            "content": {
                "quick_take": "DataWiz is a natural language data analysis tool that converts English queries to SQL and Python in seconds. Setup took 15 minutes (CSV upload + schema detection), but analyzing 1M rows was instant. Expensive ($99/month) but saves hours daily.",
                "what_it_does": "DataWiz is a no-code data analysis platform that lets you query databases and CSV files using natural language. Instead of writing SQL or Python, you type questions like 'show me top 10 customers by revenue this month' and DataWiz generates the query, runs it, and visualizes the results. It supports MySQL, PostgreSQL, CSV uploads, Google Sheets, and BigQuery. Built on GPT-4 with a custom fine-tuned model for SQL generation.",
                "installation_timeline": "**0:00 - Sign up**: Created account at datawiz.io (email + credit card for 14-day trial)\n**2:00 - Upload CSV**: Uploaded 1M row sales dataset (250 MB CSV)\n**5:00 - Schema detection**: DataWiz auto-detected column types (93% accuracy, fixed 3 columns manually)\n**8:00 - First query**: Typed 'show revenue by month' and got instant line chart\n**10:00 - Connect database**: Connected to PostgreSQL database (provided connection string)\n**15:00 - Advanced query**: Tested complex join query ('customers who bought X but not Y')\n\nTotal time: **15 minutes** (vs 2 hours for setting up a Python analytics environment)",
                "use_cases": "1. **Sales reporting**: 'Show top 10 products by revenue this quarter' → instant pivot table\n2. **Customer segmentation**: 'Customers who spent >$1000 but haven't purchased in 90 days' → 347 results\n3. **Churn analysis**: 'Customers with declining purchase frequency over 6 months' → predictive chart\n4. **A/B test analysis**: 'Compare conversion rates between test group A and B' → statistical significance calculated\n5. **Trend detection**: 'Show unusual spikes in traffic last month' → anomaly detection chart\n6. **Export automation**: Schedule daily reports to Slack/Email",
                "benchmarks": "**Query speed**: 1.2 seconds average (1M row dataset)\n**Accuracy**: 89% of natural language queries generated correct SQL (our test: 50 queries)\n**Supported data sources**: MySQL, PostgreSQL, CSV, Google Sheets, BigQuery, Snowflake\n**Max dataset size**: 10M rows on Pro plan, unlimited on Enterprise\n**Export formats**: CSV, Excel, PDF, PNG charts\n**Cost**: $99/month Pro, $299/month Enterprise",
                "strengths": "- **No coding required**: Natural language queries work 89% of the time\n- **Fast**: 1.2 second average query time on 1M rows\n- **Multi-source**: Connect databases + CSV + Google Sheets\n- **Auto-visualizations**: Automatically picks best chart type\n- **Scheduled reports**: Daily/weekly email exports",
                "weaknesses": "- **Expensive**: $99/month vs free Python/SQL\n- **Limited customization**: Can't edit generated SQL (black box)\n- **89% accuracy**: 11% of queries fail and require rephrasing\n- **No version control**: Can't track changes to queries over time\n- **Vendor lock-in**: Exporting queries doesn't include SQL code",
                "gotchas": "- **Credit card required**: Even for free trial (will charge $99/month if you forget to cancel)\n- **10M row limit**: Pro plan caps at 10M rows (must upgrade to Enterprise for more)\n- **Query history**: Only stores last 100 queries (older queries deleted)\n- **Export limits**: PDF reports capped at 20 pages (must export as CSV for larger datasets)\n- **No API**: Can't programmatically run queries (must use web UI)",
                "competitor_comparison": "**vs Mode Analytics**: Easier (no SQL required), more expensive ($99 vs $59/month), less customizable. Choose DataWiz for non-technical users.\n\n**vs Tableau**: Faster setup (15 min vs 2 days), cheaper ($99 vs $840/year), less powerful. Choose DataWiz for simple reporting.\n\n**vs Python/Pandas**: No coding (vs learning curve), more expensive ($99 vs free), less flexible. Choose DataWiz if you don't know Python.",
                "pricing_analysis": "**Free Trial**: 14 days, full Pro features, credit card required ($0)\n**Pro**: 10M rows, 5 data sources, scheduled reports ($99/month)\n**Enterprise**: Unlimited rows, unlimited sources, API access, white-label ($299/month)\n\n**Value**: At $99/month, you'd need to save 2 hours/month (assuming $50/hour developer time) to break even. Our testing showed 10 hours saved per week on reporting, making it a 20x ROI.",
                "who_should_use": "- **Product managers** who need data insights without bothering engineers\n- **Marketers** analyzing campaign performance daily\n- **Executives** who want self-service dashboards\n- **Small teams** without dedicated data analysts\n- **Anyone** who wants to avoid learning SQL",
                "who_should_skip": "- **Data scientists** who prefer Python/R control\n- **Startups on a budget** ($99/month is steep for <10 employees)\n- **Complex analytics** requiring custom ML models (DataWiz is reporting-only)\n- **Teams needing API access** (Enterprise plan required, $299/month)",
                "verdict": "DataWiz is a time-saver for non-technical users who need data insights fast. The $99/month price is high, but the 10+ hours saved weekly justify it for teams doing daily reporting. **Rating: 🟡 Yellow** - Great tool, but expensive and limited customization."
            }
        }
    ]
    
    # First, ensure we have test tools
    for review_data in mock_reviews:
        # Check if tool exists
        tool_result = db.supabase.table("tools").select("id, name").eq("name", review_data["tool_name"]).execute()
        
        if not tool_result.data:
            # Create tool
            tool_id = str(uuid4())
            db.supabase.table("tools").insert({
                "id": tool_id,
                "name": review_data["tool_name"],
                "url": f"https://{review_data['tool_name'].lower().replace(' ', '')}.com",
                "category": review_data["category"],
                "status": "tested",
                "discovered_at": datetime.utcnow().isoformat(),
                "priority_score": 80
            }).execute()
            print(f"✓ Created tool: {review_data['tool_name']}")
        else:
            tool_id = tool_result.data[0]['id']
            print(f"✓ Tool exists: {review_data['tool_name']}")
        
        # Create rating (if not exists)
        rating_result = db.supabase.table("ratings").select("id").eq("tool_id", tool_id).execute()
        
        if not rating_result.data:
            rating_id = str(uuid4())
            db.supabase.table("ratings").insert({
                "id": rating_id,
                "tool_id": tool_id,
                "rating": "green" if "Green" in review_data["content"]["verdict"] else ("yellow" if "Yellow" in review_data["content"]["verdict"] else "red"),
                "one_sentence_take": review_data["content"]["quick_take"].split('.')[0] + '.',
                "confidence_score": 85,
                "tested_at": datetime.utcnow().isoformat(),
                "tested_by": "ai_agent",
                "is_published": True
            }).execute()
            print(f"✓ Created rating for: {review_data['tool_name']}")
        else:
            rating_id = rating_result.data[0]['id']
            print(f"✓ Rating exists for: {review_data['tool_name']}")
        
        # Create review (if not exists)
        review_result = db.supabase.table("reviews").select("id").eq("tool_id", tool_id).execute()
        
        if not review_result.data:
            # Calculate word count
            word_count = sum(len(text.split()) for text in review_data["content"].values())
            
            review_id = str(uuid4())
            db.supabase.table("reviews").insert({
                "id": review_id,
                "tool_id": tool_id,
                "rating_id": rating_id,
                "content": review_data["content"],
                "word_count": word_count,
                "author": "ai_agent",
                "is_published": False,
                "created_at": datetime.utcnow().isoformat()
            }).execute()
            print(f"✓ Created review for: {review_data['tool_name']} ({word_count} words)")
        else:
            print(f"✓ Review exists for: {review_data['tool_name']}")
    
    print("\n✅ Mock reviews created successfully!")
    print("\nTest the editor by:")
    print("1. Start the backend: cd backend && python -m api.main")
    print("2. Start the frontend: cd frontend/admin-dashboard && npm run dev")
    print("3. Visit http://localhost:3001/admin/review")
    print("4. Click 'Reviews' tab and click 'Edit' on any review")


if __name__ == "__main__":
    create_mock_reviews()
