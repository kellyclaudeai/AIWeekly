# Category Assignment - Quick Start Guide

## 🚀 Quick Start

```python
from tasks.category_assignment import assign_category

# Assign category to a tool
result = assign_category(
    name="GitHub Copilot",
    description="AI-powered code completion for developers",
    url="https://github.com/features/copilot"
)

print(result)
# Output:
# {
#     'category': 'code_generation',
#     'confidence': 0.92,
#     'matched_keywords': ['code', 'copilot', 'programming'],
#     'domain_hint': True
# }
```

## 📋 Return Format

```python
{
    'category': str,              # Assigned category or "other"
    'confidence': float,          # 0.0 to 1.0 confidence score
    'matched_keywords': list,     # Keywords that matched
    'domain_hint': bool           # Whether domain provided hint
}
```

## 🏷️ Supported Categories

1. **code_generation** - Coding assistants, IDEs, autocomplete tools
2. **image_video** - Image/video generation and editing tools
3. **data_analysis** - Data analytics, dashboards, CSV tools
4. **research** - Academic search, paper summarization
5. **productivity** - Task management, workflow automation
6. **chatbots** - Conversational AI assistants
7. **other** - Default fallback for unclear tools

## 🔧 Configuration

Keywords are stored in: `backend/config/categories.json`

To add new keywords:
1. Edit `categories.json`
2. Add keywords to the relevant category's `keywords` array
3. Optionally add domain hints to `domains` array
4. No code changes or restart needed!

## 🧪 Testing

Run all tests:
```bash
cd backend
python3 tests/test_category_assignment.py
```

Run demo with examples:
```bash
cd backend
python3 scripts/demo_category_assignment.py
```

## 📖 Full Documentation

See: `/implementation-artifacts/STORY-1.8-COMPLETION.md`

---

**Story 1.8** - Category Auto-Assignment  
**Status:** ✅ Complete  
**Date:** 2026-02-28
