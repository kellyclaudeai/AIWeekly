#!/usr/bin/env python3
"""
Create Mock Data for Admin Dashboard Testing
Story 2.8: Admin Review Dashboard

Creates 10 mock ratings and 5 mock reviews for testing the admin dashboard.
"""

import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path to import utils
sys.path.append(str(Path(__file__).parent.parent))

from utils.database import db


def create_mock_ratings():
    """Create 10 mock unpublished ratings."""
    
    print("Creating mock ratings...")
    
    # Get existing tools
    tools_response = db.supabase.table("tools").select("id, name, category").limit(10).execute()
    tools = tools_response.data
    
    if len(tools) < 10:
        print(f"Warning: Only {len(tools)} tools found. Need at least 10 tools in database.")
        print("Using available tools and cycling through them...")
    
    mock_ratings = [
        {
            "rating": "green",
            "one_sentence_take": "Excellent tool with intuitive interface and fast performance. Setup was straightforward and the results exceeded expectations.",
            "test_duration_seconds": 120,
            "confidence_score": 95,
        },
        {
            "rating": "green",
            "one_sentence_take": "Solid performance across all test cases. The tool delivers on its promises with minimal friction.",
            "test_duration_seconds": 150,
            "confidence_score": 90,
        },
        {
            "rating": "yellow",
            "one_sentence_take": "Good functionality but setup requires technical knowledge. Documentation could be more comprehensive.",
            "test_duration_seconds": 240,
            "confidence_score": 78,
        },
        {
            "rating": "yellow",
            "one_sentence_take": "Works well for basic use cases but struggles with complex scenarios. Pricing is on the higher end.",
            "test_duration_seconds": 180,
            "confidence_score": 75,
        },
        {
            "rating": "red",
            "one_sentence_take": "Multiple errors during testing and poor user experience. Would not recommend at this time.",
            "test_duration_seconds": 90,
            "confidence_score": 88,
        },
        {
            "rating": "green",
            "one_sentence_take": "Outstanding AI capabilities with excellent documentation. Worth every penny of the subscription cost.",
            "test_duration_seconds": 200,
            "confidence_score": 97,
        },
        {
            "rating": "yellow",
            "one_sentence_take": "Decent results but occasional bugs and slow response times. Customer support was helpful though.",
            "test_duration_seconds": 160,
            "confidence_score": 72,
        },
        {
            "rating": "green",
            "one_sentence_take": "Impressive accuracy and speed. Integration with existing tools was seamless and well-documented.",
            "test_duration_seconds": 135,
            "confidence_score": 93,
        },
        {
            "rating": "red",
            "one_sentence_take": "Failed to deliver on core promises. Interface is confusing and results are inconsistent.",
            "test_duration_seconds": 75,
            "confidence_score": 82,
        },
        {
            "rating": "yellow",
            "one_sentence_take": "Good concept but execution needs work. Free tier is too limited for meaningful testing.",
            "test_duration_seconds": 110,
            "confidence_score": 68,
        },
    ]
    
    created_count = 0
    rating_ids = []
    
    for i, rating_data in enumerate(mock_ratings):
        tool = tools[i % len(tools)]
        
        rating_data.update({
            "tool_id": tool["id"],
            "tested_at": (datetime.utcnow() - timedelta(hours=i)).isoformat(),
            "tested_by": "ai_agent",
            "is_published": False,
            "published_at": None,
        })
        
        try:
            result = db.supabase.table("ratings").insert(rating_data).execute()
            if result.data:
                created_count += 1
                rating_ids.append(result.data[0]["id"])
                print(f"  ✓ Created rating for {tool['name']} ({rating_data['rating']})")
        except Exception as e:
            print(f"  ✗ Failed to create rating for {tool['name']}: {e}")
    
    print(f"\nCreated {created_count} mock ratings")
    return rating_ids


def create_mock_reviews():
    """Create 5 mock unpublished reviews."""
    
    print("\nCreating mock reviews...")
    
    # Get existing tools
    tools_response = db.supabase.table("tools").select("id, name, category").limit(5).execute()
    tools = tools_response.data
    
    if len(tools) < 5:
        print(f"Warning: Only {len(tools)} tools found. Need at least 5 tools in database.")
        print("Using available tools and cycling through them...")
    
    mock_reviews = [
        """# ChatGPT: The Gold Standard for Conversational AI

## Quick Take

ChatGPT sets the bar for conversational AI with exceptional language understanding and generation capabilities.

## What It Does

ChatGPT is an advanced language model that engages in natural conversations, answers questions, writes content, codes, and assists with various tasks. It leverages GPT-4 architecture to understand context and generate human-like responses across countless domains.

## Installation Timeline

Getting started takes less than 5 minutes. Simply visit chat.openai.com, create an account with email or social login, and start chatting. The interface is immediately accessible with no downloads or complex setup required.

## Use Cases

- Content writing and editing
- Code generation and debugging
- Research and information synthesis
- Creative writing and brainstorming
- Language translation
- Educational tutoring

## Strengths

- Exceptional language understanding
- Broad knowledge base
- Fast response times
- Intuitive interface
- Continuous improvements

## Weaknesses

- Can occasionally generate incorrect information
- Knowledge cutoff date limits current events
- Premium tier required for GPT-4 access
- Rate limits on free tier

## Verdict

ChatGPT remains the best all-around conversational AI for most users.""",
        
        """# GitHub Copilot: Your AI Pair Programmer

## Quick Take

GitHub Copilot transforms coding productivity with intelligent, context-aware code suggestions.

## What It Does

GitHub Copilot is an AI-powered code completion tool that suggests entire lines or blocks of code as you type. Trained on billions of lines of public code, it understands programming patterns and context to accelerate development across multiple languages.

## Installation Timeline

Installation takes 2-3 minutes through VS Code or other supported IDEs. Install the extension, sign in with your GitHub account, and activate Copilot. The tool immediately starts providing suggestions.

## Use Cases

- Boilerplate code generation
- Function completion
- Test writing
- Documentation generation
- Code refactoring
- Learning new frameworks

## Strengths

- Excellent code completion accuracy
- Supports 40+ programming languages
- Seamless IDE integration
- Learns from your coding style
- Great for learning new languages

## Weaknesses

- Subscription cost ($10/month)
- Occasionally suggests outdated patterns
- Requires internet connection
- Can suggest copyrighted code patterns

## Verdict

Essential tool for professional developers looking to boost productivity.""",
        
        """# Midjourney: Premium AI Image Generation

## Quick Take

Midjourney creates stunning AI-generated images but requires Discord access, adding friction.

## What It Does

Midjourney is an AI image generation service that creates high-quality artwork from text prompts. It excels at artistic, stylized, and photorealistic images, making it popular among artists, designers, and content creators.

## Installation Timeline

Setup takes 10-15 minutes. You need a Discord account, must join the Midjourney server, and learn the /imagine command syntax. The learning curve is steeper than competitors due to Discord's interface.

## Use Cases

- Concept art creation
- Marketing visuals
- Book illustrations
- Product mockups
- Social media content
- Creative exploration

## Strengths

- Exceptional image quality
- Strong artistic style options
- Active community
- Regular model updates
- Commercial usage rights

## Weaknesses

- Discord dependency is cumbersome
- Steep learning curve for prompts
- No free tier (trial only)
- Public generation in community channels
- Queue times during peak hours

## Verdict

Best-in-class image quality, but the Discord requirement may frustrate some users.""",
        
        """# Notion AI: Smart Note-Taking Assistant

## Quick Take

Notion AI enhances the popular workspace tool with writing assistance and content generation.

## What It Does

Notion AI integrates directly into Notion pages to help write, edit, summarize, and organize content. It can generate meeting notes, brainstorm ideas, improve writing, translate text, and extract action items from documents.

## Installation Timeline

If you already use Notion, activation is instant—just enable AI in settings. For new users, setup takes 5-10 minutes including account creation and workspace configuration.

## Use Cases

- Meeting notes and summaries
- Writing assistance
- Content ideation
- Task extraction
- Document translation
- Knowledge base creation

## Strengths

- Seamless Notion integration
- Multiple AI functions in one tool
- Familiar interface for Notion users
- Workspace-aware suggestions
- Continuous improvements

## Weaknesses

- Requires Notion subscription
- Limited compared to standalone AI tools
- Can be slow during peak times
- Additional cost on top of Notion

## Verdict

Perfect for existing Notion users, but standalone AI tools may offer more features.""",
        
        """# Jasper AI: Enterprise Content Generation

## Quick Take

Jasper AI delivers professional marketing copy at scale but comes with enterprise pricing.

## What It Does

Jasper is an AI writing assistant focused on marketing and business content. It offers 50+ templates for ads, emails, blog posts, social media, and more, with brand voice customization and SEO optimization features.

## Installation Timeline

Onboarding takes 15-20 minutes. Create an account, set up brand voice profiles, connect integrations, and explore templates. The platform offers guided tutorials for new users.

## Use Cases

- Blog post writing
- Ad copy creation
- Email marketing
- Social media content
- Product descriptions
- SEO content optimization

## Strengths

- Excellent for marketing copy
- Brand voice consistency
- 25+ languages supported
- Strong template library
- Team collaboration features

## Weaknesses

- Expensive ($49-125/month)
- Overkill for casual users
- Learning curve for templates
- Output requires editing
- Credit-based pricing can be limiting

## Verdict

Best for marketing teams and content agencies, too pricey for individuals.""",
    ]
    
    created_count = 0
    
    for i, content in enumerate(mock_reviews[:len(tools)]):
        tool = tools[i]
        
        review_data = {
            "tool_id": tool["id"],
            "content_markdown": content,
            "author": "ai_agent",
            "is_published": False,
            "published_at": None,
        }
        
        try:
            result = db.supabase.table("reviews").insert(review_data).execute()
            if result.data:
                created_count += 1
                print(f"  ✓ Created review for {tool['name']}")
        except Exception as e:
            print(f"  ✗ Failed to create review for {tool['name']}: {e}")
    
    print(f"\nCreated {created_count} mock reviews")


def main():
    """Create all mock data."""
    
    print("=" * 60)
    print("Creating Mock Data for Admin Dashboard Testing")
    print("=" * 60)
    print()
    
    # Create mock ratings
    rating_ids = create_mock_ratings()
    
    # Create mock reviews
    create_mock_reviews()
    
    print()
    print("=" * 60)
    print("Mock Data Creation Complete!")
    print("=" * 60)
    print()
    print("You can now test the admin dashboard at:")
    print("  http://localhost:3001/admin/review")
    print()
    print("Make sure the backend API is running:")
    print("  cd backend && uvicorn api.main:app --reload")
    print()


if __name__ == "__main__":
    main()
