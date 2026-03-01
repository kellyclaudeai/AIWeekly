#!/usr/bin/env python3
"""
Demo Script for Reddit Tool Extraction - Story 1.4
Demonstrates the extraction functionality with sample posts.

Usage:
    python scripts/demo_reddit_extraction.py
"""

import sys
import os
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from scripts.extract_reddit_tools import RedditToolExtractor


def main():
    print("=" * 70)
    print("Reddit Tool Extraction Demo - Story 1.4")
    print("=" * 70)
    print()
    
    # Sample Reddit posts
    sample_posts = [
        {
            'id': 'demo1',
            'title': 'Show HN: I built CodeMate - An AI coding assistant that runs locally',
            'selftext': 'After months of development, I\'m excited to share CodeMate, '
                       'a privacy-focused AI coding assistant that runs entirely on your machine. '
                       'Features include code completion, bug detection, and real-time suggestions. '
                       'No cloud dependencies, no data collection.',
            'url': 'https://github.com/example/codemate',
            'author': 'developer_pro',
            'score': 542,
            'created_utc': datetime.now().isoformat(),
            'subreddit': 'MachineLearning',
            'permalink': 'https://reddit.com/r/MachineLearning/comments/demo1',
            'num_comments': 128
        },
        {
            'id': 'demo2',
            'title': 'Announcing: ImageGen Pro - Free AI Image Generator',
            'selftext': 'We just launched ImageGen Pro! Generate stunning images from text prompts '
                       'using our custom-trained models. Try the web app or deploy locally using our '
                       'open-source repo. 100% free for personal use.',
            'url': 'https://imagegen.ai',
            'author': 'ai_creator',
            'score': 892,
            'created_utc': datetime.now().isoformat(),
            'subreddit': 'artificial',
            'permalink': 'https://reddit.com/r/artificial/comments/demo2',
            'num_comments': 234
        },
        {
            'id': 'demo3',
            'title': '[Research Paper] Novel Approach to Few-Shot Learning',
            'selftext': 'We present a new research paper on improving few-shot learning in neural networks. '
                       'Published at NeurIPS 2024. Includes benchmark results and theoretical analysis.',
            'url': 'https://arxiv.org/abs/2024.12345',
            'author': 'researcher123',
            'score': 234,
            'created_utc': datetime.now().isoformat(),
            'subreddit': 'MachineLearning',
            'permalink': 'https://reddit.com/r/MachineLearning/comments/demo3',
            'num_comments': 45
        },
        {
            'id': 'demo4',
            'title': 'I created DataViz AI: Turn CSV files into beautiful dashboards',
            'selftext': 'Tired of manually creating charts? DataViz AI automatically analyzes your data '
                       'and generates interactive dashboards. Supports CSV, Excel, and SQL databases. '
                       'Built with Python and Streamlit.',
            'url': 'https://github.com/dataviz/dataviz-ai',
            'author': 'data_scientist',
            'score': 421,
            'created_utc': datetime.now().isoformat(),
            'subreddit': 'datascience',
            'permalink': 'https://reddit.com/r/datascience/comments/demo4',
            'num_comments': 67
        }
    ]
    
    # Create extractor (skip URL validation for demo)
    extractor = RedditToolExtractor(validate_urls=False)
    
    # Process each post
    total_tools = 0
    for i, post in enumerate(sample_posts, 1):
        print(f"Post #{i}: {post['title']}")
        print(f"Subreddit: r/{post['subreddit']} | Score: {post['score']} | Author: u/{post['author']}")
        print()
        
        # Extract tools
        tools = extractor.extract_tools_from_post(post)
        
        if tools:
            print(f"  ✅ Extracted {len(tools)} tool(s):")
            for tool in tools:
                print(f"     • Name: {tool['name']}")
                print(f"       URL: {tool['url']}")
                print(f"       Slug: {tool['slug']}")
                print(f"       Category: {tool['category']} (confidence: {tool['category_confidence']})")
                print(f"       Description: {tool['description'][:80]}...")
                print()
            total_tools += len(tools)
        else:
            print("  ❌ No tools extracted (filtered or no URLs found)")
        
        print("-" * 70)
        print()
    
    # Summary
    print("=" * 70)
    print(f"Summary: Extracted {total_tools} tools from {len(sample_posts)} posts")
    print("=" * 70)


if __name__ == '__main__':
    main()
