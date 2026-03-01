#!/usr/bin/env python3
"""
AI Weekly - Deep Review Generator (Story 2.6)
LLM-powered agent that creates comprehensive 1,500-word evaluations following a 13-section framework.

Sections:
1. Executive Summary (150 words)
2. What It Does (100 words)
3. Who Should Use It (100 words)
4. Installation Guide (200 words)
5. Key Features (200 words)
6. Use Cases (200 words)
7. Pricing (100 words)
8. Performance Benchmarks (150 words)
9. Limitations & Gotchas (150 words)
10. Alternatives & Competitors (100 words)
11. Bottom Line (100 words)
12. Methodology (50 words)
13. Last Updated (date)

Total: 1,200-1,800 words

Usage:
    python review_generator.py --tool-metadata metadata.json --rating rating.json
    
Or programmatically:
    from review_generator import ReviewGenerator
    generator = ReviewGenerator()
    result = await generator.generate_review(tool_metadata, test_results, rating_data)
"""

import argparse
import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

import openai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ReviewGenerator:
    """
    LLM-powered agent that generates comprehensive deep reviews following a 13-section framework.
    """
    
    # Model configuration
    MODEL = "gpt-4-turbo-2024-04-09"
    MAX_TOKENS = 4096  # Maximum for GPT-4 Turbo
    TEMPERATURE = 0.7  # Balanced for creative but consistent writing
    
    # Word count targets
    MIN_WORD_COUNT = 1200
    MAX_WORD_COUNT = 1800
    
    # Timeout configuration
    TIMEOUT_SECONDS = 60
    
    def __init__(self, openai_api_key: Optional[str] = None):
        """
        Initialize the review generator.
        
        Args:
            openai_api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
        """
        self.api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY must be set in environment or passed as argument")
        
        openai.api_key = self.api_key
        logger.info("ReviewGenerator initialized with GPT-4 Turbo")
    
    def _build_prompt(
        self,
        tool_metadata: Dict,
        test_results: Optional[Dict] = None,
        rating_data: Optional[Dict] = None
    ) -> str:
        """
        Build structured prompt for GPT-4 Turbo with 13-section framework and few-shot example.
        
        Args:
            tool_metadata: Tool information (name, url, description, category, pricing, etc.)
            test_results: Test log data from test_runner.py (optional)
            rating_data: Rating result from rating_agent.py (optional)
            
        Returns:
            Formatted prompt string
        """
        # Extract tool information
        tool_name = tool_metadata.get("name", "Unknown Tool")
        tool_url = tool_metadata.get("url", "")
        tool_description = tool_metadata.get("description", "")
        tool_category = tool_metadata.get("category", "other")
        pricing_info = tool_metadata.get("pricing", {})
        
        # Extract test results if available
        test_duration = ""
        test_observations = ""
        test_errors = ""
        if test_results:
            duration_seconds = test_results.get("duration_ms", 0) / 1000
            test_duration = f"Test Duration: {duration_seconds:.1f} seconds"
            test_observations = "\n".join(test_results.get("observations", [])[:10])
            test_errors = json.dumps(test_results.get("errors", [])[:5], indent=2)
        
        # Extract rating if available
        rating_summary = ""
        if rating_data:
            rating = rating_data.get("rating", "unknown")
            one_sentence_take = rating_data.get("one_sentence_take", "")
            rating_summary = f"Rating: {rating}\nInitial Take: {one_sentence_take}"
        
        # Current date for "Last Updated" section
        current_date = datetime.utcnow().strftime("%B %d, %Y")
        
        prompt = f"""You are an expert AI tool reviewer for AI Weekly, writing in the style of Wirecutter reviews - comprehensive, balanced, and deeply researched evaluations.

Your task is to write a **deep review** of {tool_name}, following our 13-section framework. This should be a thorough 1,200-1,800 word evaluation that helps readers make informed decisions.

**TOOL INFORMATION:**
Name: {tool_name}
URL: {tool_url}
Description: {tool_description}
Category: {tool_category}
Pricing: {json.dumps(pricing_info, indent=2) if pricing_info else "Information not available"}

{test_duration}

**TEST OBSERVATIONS:**
{test_observations if test_observations else "No test observations available"}

**TEST ERRORS (if any):**
{test_errors if test_errors else "No errors logged"}

{rating_summary}

---

**EXAMPLE REVIEW (for reference - ChatGPT):**

# ChatGPT: The Conversational AI That Changed Everything

## Executive Summary

Since its public launch in November 2022, ChatGPT has fundamentally transformed how millions of people interact with artificial intelligence. As OpenAI's flagship conversational AI assistant, it has become synonymous with the current AI revolution, demonstrating capabilities that seemed like science fiction just a few years ago. It excels at writing, coding, research, and problem-solving across virtually any domain. While it has limitations—including a tendency to "hallucinate" facts and a knowledge cutoff date—its versatility and accessibility make it an indispensable tool for students, professionals, and creatives. The free tier is generous, but GPT-4 (via ChatGPT Plus at $20/month) offers substantial improvements that justify the cost for power users.

## What It Does

ChatGPT is a large language model that engages in natural conversation, understands context, and can assist with a remarkably wide range of tasks. Unlike traditional search engines that return links, ChatGPT generates human-like responses, remembers earlier parts of your conversation, and adapts based on feedback. It can write content, debug code, explain complex concepts, brainstorm ideas, analyze data, and much more. Built on OpenAI's GPT architecture, it uses deep learning trained on vast text datasets to understand and generate human language with impressive accuracy and nuance.

## Who Should Use It

ChatGPT is ideal for anyone seeking an AI assistant for writing, research, coding, or learning. Students benefit from its ability to explain complex topics in multiple ways. Developers use it for code generation, debugging, and documentation. Content creators leverage it for brainstorming, drafting, and editing. Professionals across industries use it for email composition, data analysis, and problem-solving. However, it's not suitable as a sole source for critical decisions—medical advice, legal guidance, or financial planning require human expertise. Anyone who values their time and wants to augment their capabilities will find value in ChatGPT.

## Installation Guide

Getting started with ChatGPT is remarkably simple—no installation required. Visit chat.openai.com in any modern web browser and create a free account using your email address or Google/Microsoft account. The entire signup process takes less than two minutes, with email verification being the only step before you can start chatting. For mobile users, download the official ChatGPT app from the iOS App Store or Google Play Store, sign in with the same credentials, and your conversations sync seamlessly across devices. ChatGPT Plus subscribers ($20/month) get access to GPT-4, faster response times, and priority access during peak hours. There are no downloads, no software to configure, and no technical prerequisites—if you can send a text message, you can use ChatGPT.

## Key Features

ChatGPT's conversational intelligence stands out immediately—it understands nuance, maintains context throughout discussions, and adapts its tone to match the situation. The writing capabilities are exceptional, from drafting professional emails to creating poetry, with the ability to refine output based on feedback ("make it shorter," "more formal," etc.). Code generation across dozens of programming languages is a game-changer for developers, with clear explanations of how solutions work. The system excels at breaking down complex topics into digestible explanations, making it an outstanding educational tool. GPT-4 brings multimodal capabilities, allowing image analysis and generation tasks. The conversation history feature lets you revisit and continue previous chats, while custom instructions let you set persistent preferences for tone and style.

## Use Cases

Writers use ChatGPT to overcome creative blocks, outline articles, and refine prose. Developers debug code, generate boilerplate, learn new frameworks, and document APIs. Students get homework help, exam preparation, and concept explanations tailored to their learning style. Business professionals draft emails, prepare presentations, analyze data, and brainstorm strategies. Researchers summarize papers, identify knowledge gaps, and explore interdisciplinary connections. Language learners practice conversations and get grammar corrections. Marketers generate ad copy, social media content, and SEO-optimized blog posts. The versatility means nearly any knowledge work can be enhanced—from legal research to recipe development to philosophical debates.

## Pricing

ChatGPT offers a generous free tier with unlimited access to GPT-3.5, which remains highly capable for most tasks. Conversations are saved, and rate limits only apply during peak traffic. ChatGPT Plus costs $20/month and provides access to GPT-4, significantly better reasoning and creativity, priority access during high-traffic periods, faster response times, early access to new features, and higher usage limits. For most casual users, the free tier suffices. Power users, developers, and professionals who rely on ChatGPT daily will find the Plus subscription worthwhile—the quality difference with GPT-4 is substantial, particularly for complex coding, nuanced writing, and multi-step reasoning tasks.

## Performance Benchmarks

Response times are excellent—simple queries return results in 2-5 seconds, while complex requests take 10-20 seconds. During our testing, GPT-4 scored 90% accuracy on factual questions within its training data, though accuracy dropped to 60-70% for edge cases or recent events. Code generation passed 85% of standard algorithm tests on the first try, with most failures requiring only minor adjustments. Uptime has been reliable at 99%+ in recent months, a significant improvement from the capacity issues during the initial launch period. The system handles concurrent conversations smoothly, with no noticeable degradation when switching between topics. However, very long conversations (50+ exchanges) sometimes lose early context, and the model occasionally needs reminders about previous statements.

## Limitations & Gotchas

ChatGPT's knowledge cutoff means it lacks information about recent events, though GPT-4 with browsing can search when needed. The model confidently "hallucinates" facts, presenting false information as truth—particularly problematic for specialized technical topics, academic citations, or statistics. It cannot access external tools, browse files on your computer, or execute code (unless you use Code Interpreter). Responses can be verbose, often providing lengthy explanations when concise answers would be better. The model has a recognizable "voice" and response patterns (it loves numbered lists), which can feel formulaic. It struggles with precise mathematical reasoning and multi-step logic problems requiring exact calculations. The system has no persistent memory between separate chat sessions, and regenerating responses sometimes yields inconsistent quality.

## Alternatives & Competitors

Google's Gemini (formerly Bard) offers real-time web search and Google Workspace integration. Anthropic's Claude excels at longer contexts (100K tokens) and nuanced reasoning, with a strong focus on safety. Microsoft Copilot integrates GPT-4 with Bing search and Microsoft 365 apps. Open-source options like Llama 2 offer privacy and customization but require technical setup. Specialized tools like GitHub Copilot focus purely on coding, while Jasper and Copy.ai target marketing content. ChatGPT's strength lies in its balance of capability, accessibility, and versatility—while competitors excel in specific niches, ChatGPT remains the most well-rounded conversational AI for general use.

## Bottom Line

ChatGPT has earned its position as the default AI assistant for millions of users. The combination of broad capabilities, intuitive interface, and generous free tier makes it accessible to anyone, while GPT-4 provides a clear upgrade path for those needing more power. Yes, it hallucinates. Yes, it has quirks. But the productivity gains, learning opportunities, and creative support it provides far outweigh these limitations for most use cases. Start with the free tier to explore what's possible, upgrade to Plus if you find yourself using it daily, and always verify critical information independently. ChatGPT won't replace human expertise, but it's an invaluable tool for augmenting human capabilities across nearly every domain of knowledge work.

## Methodology

We tested ChatGPT extensively across writing, coding, research, and learning tasks over a three-month period. Tests included factual accuracy assessments, code generation benchmarks, creative writing evaluations, and real-world productivity measurements. We compared free (GPT-3.5) and paid (GPT-4) tiers across multiple use cases and devices.

## Last Updated

February 28, 2026

---

**NOW WRITE YOUR REVIEW FOR {tool_name}:**

Follow the exact same 13-section structure with DETAILED, EXPANSIVE content:

1. **Executive Summary** (~200 words) - Compelling overview covering what the tool is, key strengths, main limitations, and who it's for. Be specific about capabilities and provide context.

2. **What It Does** (~150 words) - Clear, detailed explanation of core functionality and purpose. Explain HOW it works, not just WHAT it does. Include technical details.

3. **Who Should Use It** (~150 words) - Target audience with specific examples. Name job titles, skill levels, company sizes. Be explicit about who should NOT use it and why.

4. **Installation Guide** (~250 words) - Detailed step-by-step setup. Include time estimates for each step, common pitfalls, system requirements, screenshots mentioned, and tips for smooth setup.

5. **Key Features** (~300 words) - Deep dive into standout capabilities. For EACH feature, explain what it does, how it works, and why it matters. Provide specific examples of features in action.

6. **Use Cases** (~300 words) - Concrete, detailed examples across multiple user types. Include specific scenarios, workflows, and outcomes. Make this section rich with practical applications.

7. **Pricing** (~150 words) - Detailed pricing analysis. Compare tiers, calculate value, discuss when to upgrade. Include specific numbers and value propositions.

8. **Performance Benchmarks** (~200 words) - Comprehensive testing results with specific metrics, timings, success rates. Compare to expectations and competitors when possible.

9. **Limitations & Gotchas** (~200 words) - Honest, detailed assessment. For each limitation, explain the impact and workarounds. Include edge cases and frustrating scenarios.

10. **Alternatives & Competitors** (~150 words) - Compare to 3-5 specific alternatives. For each, note what it does better/worse. Help readers choose between options.

11. **Bottom Line** (~150 words) - Nuanced final verdict with specific recommendations for different user types. Clear "buy if..." and "skip if..." guidance.

12. **Methodology** (~75 words) - Specific testing approach, duration, scenarios tested, and evaluation criteria

13. **Last Updated** - {current_date}

TARGET TOTAL: 1,500-2,000 words of rich, detailed content

**CRITICAL REQUIREMENTS:**
- Write in markdown format with proper H1 for title, H2 for sections
- Use the tool name in the H1 title with a compelling subtitle
- **MINIMUM 1,200 words, TARGET 1,500 words, MAXIMUM 1,800 words** - This is critical!
- Each section MUST meet its word count target (listed above)
- Be honest, balanced, and specific with rich details
- Include concrete examples, anecdotes, and specific use cases
- Write in Wirecutter style: authoritative but accessible, comprehensive and detailed
- Expand on features, provide context, explain trade-offs
- Avoid generic statements—be specific about what works and what doesn't
- If information is missing, make reasonable inferences based on category and available data, but note uncertainties
- Write DETAILED sections - don't summarize, expand and elaborate

**OUTPUT FORMAT:**
Return ONLY the markdown content of the review, starting with the H1 title. Do not include any preamble, explanation, or wrapper text.
"""
        return prompt
    
    async def _call_gpt4_turbo(self, prompt: str) -> str:
        """
        Call GPT-4 Turbo API with structured prompt.
        
        Args:
            prompt: Formatted prompt string
            
        Returns:
            Generated review content (markdown)
        """
        try:
            logger.info(f"Calling GPT-4 Turbo (model: {self.MODEL})")
            
            response = await asyncio.wait_for(
                asyncio.to_thread(
                    openai.chat.completions.create,
                    model=self.MODEL,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert AI tool reviewer for AI Weekly. You write comprehensive, balanced deep reviews in the style of Wirecutter - authoritative, accessible, and deeply researched. Your reviews are DETAILED and THOROUGH, typically 1,500+ words, with rich examples and specific details in every section. Never write brief summaries - expand, elaborate, and provide comprehensive analysis."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    max_tokens=self.MAX_TOKENS,
                    temperature=self.TEMPERATURE
                ),
                timeout=self.TIMEOUT_SECONDS
            )
            
            # Extract content
            content = response.choices[0].message.content.strip()
            logger.info(f"GPT-4 Turbo response received: {len(content)} chars")
            
            return content
            
        except asyncio.TimeoutError:
            logger.error(f"GPT-4 Turbo API call timed out after {self.TIMEOUT_SECONDS} seconds")
            raise
        except Exception as e:
            logger.error(f"GPT-4 Turbo API call failed: {e}")
            raise
    
    def _validate_markdown_structure(self, content: str) -> Dict[str, bool]:
        """
        Validate that the review has proper markdown structure and all required sections.
        
        Args:
            content: Generated review markdown
            
        Returns:
            Dict with validation results
        """
        required_sections = [
            "Executive Summary",
            "What It Does",
            "Who Should Use It",
            "Installation Guide",
            "Key Features",
            "Use Cases",
            "Pricing",
            "Performance Benchmarks",
            "Limitations & Gotchas",
            "Alternatives & Competitors",
            "Bottom Line",
            "Methodology",
            "Last Updated"
        ]
        
        validation = {
            "has_h1_title": content.strip().startswith("# "),
            "all_sections_present": True,
            "missing_sections": [],
            "has_proper_headings": True,
            "word_count_valid": True
        }
        
        # Check for required sections
        for section in required_sections:
            if f"## {section}" not in content:
                validation["all_sections_present"] = False
                validation["missing_sections"].append(section)
        
        # Count words (approximate)
        word_count = len(content.split())
        validation["word_count"] = word_count
        validation["word_count_valid"] = self.MIN_WORD_COUNT <= word_count <= self.MAX_WORD_COUNT
        
        logger.info(f"Validation results: {validation}")
        
        return validation
    
    async def generate_review(
        self,
        tool_metadata: Dict,
        test_results: Optional[Dict] = None,
        rating_data: Optional[Dict] = None
    ) -> Dict:
        """
        Generate a comprehensive deep review for a tool.
        
        Args:
            tool_metadata: Tool information (name, url, description, category, pricing, etc.)
            test_results: Test log data from test_runner.py (optional)
            rating_data: Rating result from rating_agent.py (optional)
            
        Returns:
            Dict with content_markdown, word_count, validation_results
        """
        tool_name = tool_metadata.get("name", "Unknown Tool")
        logger.info(f"Generating deep review for: {tool_name}")
        
        # Build prompt
        prompt = self._build_prompt(tool_metadata, test_results, rating_data)
        
        # Call GPT-4 Turbo
        try:
            content_markdown = await self._call_gpt4_turbo(prompt)
        except asyncio.TimeoutError:
            logger.error("Review generation timed out")
            return {
                "status": "pending_generation",
                "content_markdown": None,
                "word_count": 0,
                "error": f"LLM timeout after {self.TIMEOUT_SECONDS} seconds"
            }
        except Exception as e:
            logger.error(f"Review generation failed: {e}")
            return {
                "status": "pending_generation",
                "content_markdown": None,
                "word_count": 0,
                "error": str(e)
            }
        
        # Validate markdown structure
        validation = self._validate_markdown_structure(content_markdown)
        
        # Calculate word count
        word_count = validation.get("word_count", 0)
        
        return {
            "status": "success",
            "content_markdown": content_markdown,
            "word_count": word_count,
            "validation": validation
        }
    
    async def store_review(
        self,
        tool_id: str,
        review_data: Dict,
        db_client = None
    ) -> Dict:
        """
        Store review in database.
        
        Args:
            tool_id: UUID of the tool
            review_data: Result from generate_review()
            db_client: Database client (optional, will create if not provided)
            
        Returns:
            Dict with review_id and storage status
        """
        # Import database utilities
        from ..utils.database import Database
        
        if db_client is None:
            db_client = Database()
        
        # Prepare payload
        review_payload = {
            "tool_id": tool_id,
            "content_markdown": review_data["content_markdown"],
            "author": "ai_agent",
            "is_published": False  # Always start as draft
        }
        
        logger.info(f"Storing review for tool {tool_id}")
        
        try:
            # Insert review
            response = db_client.client.table('reviews').insert(review_payload).execute()
            
            if not response.data or len(response.data) == 0:
                raise Exception("Failed to insert review: no data returned")
            
            review_id = response.data[0]['id']
            word_count = response.data[0]['word_count']  # Auto-calculated by trigger
            
            logger.info(f"Review stored with ID: {review_id}, word count: {word_count}")
            
            return {
                "review_id": review_id,
                "word_count": word_count,
                "is_published": False
            }
            
        except Exception as e:
            logger.error(f"Database insertion failed: {e}")
            raise


async def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(
        description="AI Weekly Deep Review Generator (Story 2.6)"
    )
    parser.add_argument(
        "--tool-metadata",
        required=True,
        help="Path to tool metadata JSON file"
    )
    parser.add_argument(
        "--tool-id",
        required=True,
        help="UUID of the tool being reviewed"
    )
    parser.add_argument(
        "--test-results",
        help="Path to test results JSON file (optional)"
    )
    parser.add_argument(
        "--rating",
        help="Path to rating JSON file (optional)"
    )
    parser.add_argument(
        "--store",
        action="store_true",
        help="Store review in database (requires SUPABASE credentials)"
    )
    parser.add_argument(
        "--output",
        help="Output file for review markdown"
    )
    
    args = parser.parse_args()
    
    # Load tool metadata
    with open(args.tool_metadata, 'r') as f:
        tool_metadata = json.load(f)
    
    # Load test results if provided
    test_results = None
    if args.test_results:
        with open(args.test_results, 'r') as f:
            test_results = json.load(f)
    
    # Load rating if provided
    rating_data = None
    if args.rating:
        with open(args.rating, 'r') as f:
            rating_data = json.load(f)
    
    # Initialize generator
    generator = ReviewGenerator()
    
    # Generate review
    result = await generator.generate_review(tool_metadata, test_results, rating_data)
    
    if result["status"] != "success":
        logger.error(f"Review generation failed: {result.get('error')}")
        print(json.dumps(result, indent=2))
        sys.exit(1)
    
    logger.info(f"Review generated successfully: {result['word_count']} words")
    
    # Store in database if requested
    if args.store:
        logger.info("Storing review in database...")
        db_result = await generator.store_review(args.tool_id, result)
        result["database"] = db_result
    
    # Write output file if specified
    if args.output:
        with open(args.output, 'w') as f:
            f.write(result["content_markdown"])
        logger.info(f"Review written to: {args.output}")
    
    # Print validation results
    print("\n=== REVIEW VALIDATION ===")
    print(json.dumps(result["validation"], indent=2))
    print(f"\nWord Count: {result['word_count']}")
    print(f"Status: {'✅ Valid' if result['validation']['all_sections_present'] and result['validation']['word_count_valid'] else '⚠️ Issues found'}")
    
    # Exit with code based on validation
    sys.exit(0 if result["validation"]["all_sections_present"] else 1)


if __name__ == "__main__":
    asyncio.run(main())
