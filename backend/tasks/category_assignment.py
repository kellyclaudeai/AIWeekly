"""
Category Auto-Assignment Module
Story 1.8 - AI Weekly Tool Discovery

This module provides automatic category assignment for discovered AI tools
using keyword matching and domain heuristics.
"""

import json
import os
from typing import Dict, List, Tuple
from urllib.parse import urlparse


class CategoryAssigner:
    """Assigns categories to AI tools based on keywords and domain hints."""
    
    def __init__(self, config_path: str = None):
        """
        Initialize the CategoryAssigner with keyword configuration.
        
        Args:
            config_path: Path to categories.json config file. If None, uses default location.
        """
        if config_path is None:
            # Default to config/categories.json relative to this file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            config_path = os.path.join(current_dir, '..', 'config', 'categories.json')
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            self.categories = config['categories']
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text for case-insensitive matching."""
        return text.lower() if text else ""
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        try:
            parsed = urlparse(url)
            return parsed.netloc.lower()
        except Exception:
            return ""
    
    def _count_keyword_matches(self, text: str, keywords: List[str]) -> int:
        """
        Count how many keywords match in the text.
        Supports multi-word keyword phrases.
        
        Args:
            text: Normalized text to search in
            keywords: List of keywords/phrases to search for
            
        Returns:
            Number of keyword matches found
        """
        matches = 0
        for keyword in keywords:
            keyword_lower = keyword.lower()
            # Check if multi-word phrase or single word
            if ' ' in keyword_lower:
                # Multi-word phrase: match as complete phrase
                if keyword_lower in text:
                    matches += 1
            else:
                # Single word: match as word boundary
                if keyword_lower in text:
                    matches += 1
        return matches
    
    def _check_domain_hint(self, domain: str) -> Tuple[str, float]:
        """
        Check if domain provides a category hint.
        
        Args:
            domain: Normalized domain name
            
        Returns:
            Tuple of (category_name, confidence_boost) or (None, 0.0)
        """
        for category_name, category_data in self.categories.items():
            if 'domains' in category_data:
                for hint_domain in category_data['domains']:
                    if hint_domain.lower() in domain:
                        return (category_name, 0.15)  # 15% confidence boost
        return (None, 0.0)
    
    def assign_category(self, name: str, description: str, url: str) -> Dict[str, any]:
        """
        Assign a category to a tool based on name, description, and URL.
        
        Args:
            name: Tool name
            description: Tool description (can be None or empty)
            url: Tool URL
            
        Returns:
            Dictionary with keys:
                - category: str (assigned category name)
                - confidence: float (0.0-1.0, confidence score)
                - matched_keywords: list (keywords that matched)
                - domain_hint: bool (whether domain provided a hint)
        """
        # Normalize inputs
        name = name or ""
        description = description or ""
        url = url or ""
        
        combined_text = self._normalize_text(f"{name} {description}")
        domain = self._extract_domain(url)
        
        # Track category scores
        category_scores = {}
        category_keywords_matched = {}
        
        # Count keyword matches for each category
        for category_name, category_data in self.categories.items():
            keywords = category_data.get('keywords', [])
            matches = self._count_keyword_matches(combined_text, keywords)
            category_scores[category_name] = matches
            category_keywords_matched[category_name] = []
            
            # Track which keywords matched (for debugging/transparency)
            for keyword in keywords:
                if keyword.lower() in combined_text:
                    category_keywords_matched[category_name].append(keyword)
        
        # Check domain hint
        domain_category, domain_boost = self._check_domain_hint(domain)
        has_domain_hint = domain_category is not None
        
        # Find category with highest score
        max_score = max(category_scores.values()) if category_scores else 0
        
        if max_score == 0:
            # No keywords matched
            if has_domain_hint:
                # Use domain hint as fallback
                return {
                    'category': domain_category,
                    'confidence': 0.4 + domain_boost,  # Domain-only = lower confidence
                    'matched_keywords': [],
                    'domain_hint': True
                }
            else:
                # No matches at all, assign "other"
                return {
                    'category': 'other',
                    'confidence': 0.0,
                    'matched_keywords': [],
                    'domain_hint': False
                }
        
        # Find all categories with max score (handle ties)
        top_categories = [cat for cat, score in category_scores.items() if score == max_score]
        
        # If there's a tie, prefer domain hint if it matches one of the top categories
        if len(top_categories) > 1 and has_domain_hint and domain_category in top_categories:
            assigned_category = domain_category
        else:
            # Otherwise, pick first (alphabetically for determinism)
            assigned_category = sorted(top_categories)[0]
        
        # Calculate confidence score
        # Base confidence: ratio of matched keywords to total keywords in category
        total_keywords = len(self.categories[assigned_category].get('keywords', []))
        matched_count = category_scores[assigned_category]
        
        if total_keywords > 0:
            base_confidence = min(1.0, matched_count / (total_keywords * 0.3))  # 30% of keywords = 100% confidence
        else:
            base_confidence = 0.5
        
        # Apply domain boost if applicable
        if has_domain_hint and domain_category == assigned_category:
            confidence = min(1.0, base_confidence + domain_boost)
            # If we have both keyword matches AND domain hint, boost confidence further
            if matched_count > 0:
                confidence = min(1.0, confidence + 0.1)  # Additional 10% boost for combined signals
        else:
            confidence = base_confidence
        
        # Manual override: if confidence < 0.5, assign "other"
        # UNLESS we have a domain hint that matches, which is a strong signal
        if confidence < 0.5 and not (has_domain_hint and domain_category == assigned_category and matched_count > 0):
            return {
                'category': 'other',
                'confidence': confidence,
                'matched_keywords': category_keywords_matched[assigned_category],
                'domain_hint': has_domain_hint
            }
        
        return {
            'category': assigned_category,
            'confidence': round(confidence, 2),
            'matched_keywords': category_keywords_matched[assigned_category],
            'domain_hint': has_domain_hint
        }


def assign_category(name: str, description: str, url: str) -> Dict[str, any]:
    """
    Convenience function to assign category without creating CategoryAssigner instance.
    
    Args:
        name: Tool name
        description: Tool description
        url: Tool URL
        
    Returns:
        Dictionary with category assignment result
    """
    assigner = CategoryAssigner()
    return assigner.assign_category(name, description, url)


# Example usage
if __name__ == "__main__":
    # Test cases
    test_cases = [
        ("GitHub Copilot", "AI-powered code completion for developers", "https://github.com/features/copilot"),
        ("Midjourney", "Generate stunning images from text prompts", "https://midjourney.com"),
        ("ChatGPT", "Conversational AI assistant powered by GPT-4", "https://openai.com/chatgpt"),
        ("DataViz Pro", "Create beautiful dashboards from CSV and Excel files", "https://datavizpro.com"),
        ("ArXiv Helper", "Search and summarize academic papers from arXiv", "https://arxiv.org/helper"),
        ("TaskMaster", "Productivity tool for task management and workflow automation", "https://notion.so/taskmaster"),
    ]
    
    print("Category Assignment Test Cases:\n")
    for name, description, url in test_cases:
        result = assign_category(name, description, url)
        print(f"Tool: {name}")
        print(f"  Category: {result['category']}")
        print(f"  Confidence: {result['confidence']:.2f}")
        print(f"  Matched Keywords: {result['matched_keywords']}")
        print(f"  Domain Hint: {result['domain_hint']}")
        print()
