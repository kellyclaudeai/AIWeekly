#!/usr/bin/env python3
"""
Demo Script for Category Auto-Assignment
Story 1.8 - AI Weekly Tool Discovery

This script demonstrates the category assignment functionality
with real-world AI tool examples.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from tasks.category_assignment import assign_category


def print_separator():
    """Print a visual separator."""
    print("\n" + "="*80 + "\n")


def demo_category_assignment():
    """Demonstrate category assignment with various AI tools."""
    
    print("="*80)
    print("AI WEEKLY - CATEGORY AUTO-ASSIGNMENT DEMO")
    print("Story 1.8: Category Assignment with Keyword Matching & Domain Hints")
    print("="*80)
    
    # Real-world AI tool examples
    test_tools = [
        {
            "name": "GitHub Copilot",
            "description": "AI pair programmer that helps you write code faster. Autocomplete suggestions powered by OpenAI Codex.",
            "url": "https://github.com/features/copilot"
        },
        {
            "name": "Cursor",
            "description": "AI-first code editor. Write, edit, and chat about your code with GPT-4.",
            "url": "https://cursor.sh"
        },
        {
            "name": "Midjourney",
            "description": "Create stunning AI-generated images and art from text prompts. One of the best text-to-image models.",
            "url": "https://midjourney.com"
        },
        {
            "name": "Runway ML",
            "description": "Generate and edit videos with AI. Create animations, remove backgrounds, and more.",
            "url": "https://runwayml.com"
        },
        {
            "name": "ChatGPT",
            "description": "Conversational AI assistant powered by GPT-4. Chat, ask questions, get help with tasks.",
            "url": "https://chat.openai.com"
        },
        {
            "name": "Claude",
            "description": "AI assistant by Anthropic. Safe, helpful chatbot for conversations and complex tasks.",
            "url": "https://claude.ai"
        },
        {
            "name": "Julius AI",
            "description": "Analyze CSV and Excel data with AI. Create dashboards, charts, and get insights from your data.",
            "url": "https://julius.ai"
        },
        {
            "name": "Rows",
            "description": "Spreadsheet with built-in AI. Analyze data, create reports, and automate workflows.",
            "url": "https://rows.com"
        },
        {
            "name": "Elicit",
            "description": "AI research assistant. Search academic papers, find literature, and summarize research from arXiv.",
            "url": "https://elicit.org"
        },
        {
            "name": "Consensus",
            "description": "Search engine for research papers. Find scientific studies and academic literature with AI.",
            "url": "https://consensus.app"
        },
        {
            "name": "Motion",
            "description": "AI-powered calendar and task management. Automatically schedule your day for maximum productivity.",
            "url": "https://usemotion.com"
        },
        {
            "name": "Notion AI",
            "description": "AI assistant for notes, tasks, and productivity. Automate workflows in your Notion workspace.",
            "url": "https://notion.so/product/ai"
        },
        {
            "name": "Replit AI",
            "description": "AI coding assistant for the Replit IDE. Write, debug, and deploy code faster.",
            "url": "https://replit.com/ai"
        },
        {
            "name": "Perplexity AI",
            "description": "AI-powered search engine and chat interface. Get answers with citations.",
            "url": "https://perplexity.ai"
        },
        {
            "name": "DALL-E 3",
            "description": "Generate realistic images and art with OpenAI's dalle text-to-image model.",
            "url": "https://openai.com/dall-e-3"
        },
    ]
    
    # Group by expected category for cleaner output
    categories_shown = set()
    
    for i, tool in enumerate(test_tools, 1):
        result = assign_category(tool['name'], tool['description'], tool['url'])
        
        # Print category header if first tool in this category
        if result['category'] not in categories_shown:
            if categories_shown:  # Not the first category
                print_separator()
            print(f"📁 CATEGORY: {result['category'].upper().replace('_', ' ')}")
            print("-" * 80)
            categories_shown.add(result['category'])
        
        # Print tool info
        print(f"\n{i}. {tool['name']}")
        print(f"   URL: {tool['url']}")
        print(f"   Description: {tool['description'][:80]}{'...' if len(tool['description']) > 80 else ''}")
        print(f"   ➜ Category: {result['category']}")
        print(f"   ➜ Confidence: {result['confidence']:.2f} ({int(result['confidence']*100)}%)")
        print(f"   ➜ Matched Keywords: {', '.join(result['matched_keywords'][:5])}")
        if result['matched_keywords'] and len(result['matched_keywords']) > 5:
            print(f"      + {len(result['matched_keywords']) - 5} more...")
        print(f"   ➜ Domain Hint: {'Yes ✓' if result['domain_hint'] else 'No'}")
    
    print_separator()
    print("✅ Demo completed!")
    print(f"📊 Total tools tested: {len(test_tools)}")
    print(f"📁 Categories assigned: {len(categories_shown)}")
    print("\nTo test your own tools:")
    print("  from tasks.category_assignment import assign_category")
    print("  result = assign_category(name, description, url)")
    print_separator()


def demo_edge_cases():
    """Demonstrate edge case handling."""
    
    print("\n🔍 EDGE CASE DEMONSTRATIONS")
    print("="*80)
    
    edge_cases = [
        {
            "name": "Mystery Tool",
            "description": "A tool that doesn't match any keywords",
            "url": "https://mysterytool.com",
            "note": "No keyword matches → should assign 'other'"
        },
        {
            "name": "MultiTool",
            "description": "Generate code and create images with AI",
            "url": "https://multitool.io",
            "note": "Matches multiple categories → picks highest score"
        },
        {
            "name": "",
            "description": "",
            "url": "https://example.com",
            "note": "Empty strings → should assign 'other' with 0 confidence"
        },
        {
            "name": "NewGitHubTool",
            "description": "A new tool",
            "url": "https://github.com/user/newtool",
            "note": "Domain hint only → uses github.com hint"
        },
    ]
    
    for i, case in enumerate(edge_cases, 1):
        print(f"\n{i}. {case['note']}")
        print(f"   Input: name='{case['name']}', description='{case['description']}'")
        print(f"   URL: {case['url']}")
        
        result = assign_category(case['name'], case['description'], case['url'])
        
        print(f"   ➜ Result: {result['category']} (confidence: {result['confidence']:.2f})")
        if result['matched_keywords']:
            print(f"   ➜ Matched: {', '.join(result['matched_keywords'])}")
        if result['domain_hint']:
            print(f"   ➜ Domain hint used: ✓")
    
    print("\n" + "="*80)


if __name__ == "__main__":
    # Run the main demo
    demo_category_assignment()
    
    # Show edge cases
    demo_edge_cases()
    
    print("\n✨ For more examples, see: /backend/tests/test_category_assignment.py")
    print("📖 Documentation: /implementation-artifacts/STORY-1.8-COMPLETION.md\n")
