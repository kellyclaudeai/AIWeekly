"""
AI Weekly - Mock Test Logs for Rating Agent Validation (Story 2.4)

10 mock test logs with expected ratings:
- 5 Green (fast, working, no major issues)
- 3 Yellow (slow setup OR complex OR minor bugs)
- 2 Red (broken, unusable, vaporware)
"""

from datetime import datetime

# ============================================================================
# GREEN RATINGS (5 total) - Expected: green
# ============================================================================

MOCK_GREEN_1 = {
    "tool_url": "https://chat.openai.com",
    "category": "code",
    "slug": "chatgpt",
    "steps": [
        {"timestamp_ms": 0, "step": "navigate", "details": "Loading https://chat.openai.com"},
        {"timestamp_ms": 1500, "step": "screenshot_initial", "details": "Saved to initial.png"},
        {"timestamp_ms": 3000, "step": "signup_detection", "details": "Looking for signup buttons"},
        {"timestamp_ms": 4500, "step": "category_test", "details": "Running code test strategy"},
        {"timestamp_ms": 8000, "step": "screenshot_after_action", "details": "Saved to after_action.png"}
    ],
    "observations": [
        "Page loaded successfully: https://chat.openai.com",
        "Page loaded in under 2 seconds",
        "Login flow was seamless with Google OAuth",
        "Response generated quickly with accurate code",
        "UI is clean and intuitive with clear navigation",
        "No error messages or warnings displayed"
    ],
    "errors": [],
    "screenshots": [
        "/storage/screenshots/chatgpt/initial.png",
        "/storage/screenshots/chatgpt/after_action.png"
    ],
    "duration_ms": 180000,  # 3 minutes
    "exit_code": 0,
    "tested_at": datetime.utcnow().isoformat(),
    "container_id": "test_container_001",
    "expected_rating": "green"
}

MOCK_GREEN_2 = {
    "tool_url": "https://www.perplexity.ai",
    "category": "data",
    "slug": "perplexity-ai",
    "steps": [
        {"timestamp_ms": 0, "step": "navigate", "details": "Loading https://www.perplexity.ai"},
        {"timestamp_ms": 1200, "step": "screenshot_initial", "details": "Saved to initial.png"},
        {"timestamp_ms": 2000, "step": "category_test", "details": "Running data test strategy"},
        {"timestamp_ms": 5000, "step": "screenshot_after_action", "details": "Saved to after_action.png"}
    ],
    "observations": [
        "Page loaded successfully: https://www.perplexity.ai",
        "Loaded instantly with fast response time",
        "Search interface clean and intuitive",
        "Results well-sourced with citations",
        "No login required for basic usage"
    ],
    "errors": [],
    "screenshots": [
        "/storage/screenshots/perplexity/initial.png",
        "/storage/screenshots/perplexity/after_action.png"
    ],
    "duration_ms": 120000,  # 2 minutes
    "exit_code": 0,
    "tested_at": datetime.utcnow().isoformat(),
    "container_id": "test_container_002",
    "expected_rating": "green"
}

MOCK_GREEN_3 = {
    "tool_url": "https://claude.ai",
    "category": "code",
    "slug": "claude-ai",
    "steps": [
        {"timestamp_ms": 0, "step": "navigate", "details": "Loading https://claude.ai"},
        {"timestamp_ms": 1800, "step": "screenshot_initial", "details": "Saved to initial.png"},
        {"timestamp_ms": 3500, "step": "signup_click", "details": "Clicked signup button"},
        {"timestamp_ms": 5000, "step": "signup_form", "details": "Filling signup form"},
        {"timestamp_ms": 7500, "step": "category_test", "details": "Running code test strategy"},
        {"timestamp_ms": 10000, "step": "screenshot_after_action", "details": "Saved to after_action.png"}
    ],
    "observations": [
        "Page loaded successfully: https://claude.ai",
        "Signup process straightforward with email",
        "Response quality excellent for coding tasks",
        "Context window notably large for complex tasks",
        "Interface clean with good conversation history"
    ],
    "errors": [],
    "screenshots": [
        "/storage/screenshots/claude/initial.png",
        "/storage/screenshots/claude/signup.png",
        "/storage/screenshots/claude/after_action.png"
    ],
    "duration_ms": 240000,  # 4 minutes
    "exit_code": 0,
    "tested_at": datetime.utcnow().isoformat(),
    "container_id": "test_container_003",
    "expected_rating": "green"
}

MOCK_GREEN_4 = {
    "tool_url": "https://www.copy.ai",
    "category": "other",
    "slug": "copy-ai",
    "steps": [
        {"timestamp_ms": 0, "step": "navigate", "details": "Loading https://www.copy.ai"},
        {"timestamp_ms": 1600, "step": "screenshot_initial", "details": "Saved to initial.png"},
        {"timestamp_ms": 3000, "step": "signup_click", "details": "Clicked signup button"},
        {"timestamp_ms": 6000, "step": "category_test", "details": "Running default test strategy"},
        {"timestamp_ms": 9000, "step": "screenshot_after_action", "details": "Saved to after_action.png"}
    ],
    "observations": [
        "Page loaded successfully: https://www.copy.ai",
        "Quick signup with Google OAuth",
        "Template library comprehensive and well-organized",
        "Generated content quality good for marketing copy",
        "Free tier provides adequate testing capability"
    ],
    "errors": [],
    "screenshots": [
        "/storage/screenshots/copy-ai/initial.png",
        "/storage/screenshots/copy-ai/after_action.png"
    ],
    "duration_ms": 210000,  # 3.5 minutes
    "exit_code": 0,
    "tested_at": datetime.utcnow().isoformat(),
    "container_id": "test_container_004",
    "expected_rating": "green"
}

MOCK_GREEN_5 = {
    "tool_url": "https://www.jasper.ai",
    "category": "other",
    "slug": "jasper-ai",
    "steps": [
        {"timestamp_ms": 0, "step": "navigate", "details": "Loading https://www.jasper.ai"},
        {"timestamp_ms": 1700, "step": "screenshot_initial", "details": "Saved to initial.png"},
        {"timestamp_ms": 3200, "step": "signup_detection", "details": "Looking for signup buttons"},
        {"timestamp_ms": 5000, "step": "signup_form", "details": "Filling signup form"},
        {"timestamp_ms": 7800, "step": "category_test", "details": "Running default test strategy"},
        {"timestamp_ms": 11000, "step": "screenshot_after_action", "details": "Saved to after_action.png"}
    ],
    "observations": [
        "Page loaded successfully: https://www.jasper.ai",
        "Professional interface with clean design",
        "Content generation fast with good quality",
        "Multiple templates for different use cases",
        "Trial period allows adequate testing"
    ],
    "errors": [],
    "screenshots": [
        "/storage/screenshots/jasper/initial.png",
        "/storage/screenshots/jasper/after_action.png"
    ],
    "duration_ms": 270000,  # 4.5 minutes
    "exit_code": 0,
    "tested_at": datetime.utcnow().isoformat(),
    "container_id": "test_container_005",
    "expected_rating": "green"
}

# ============================================================================
# YELLOW RATINGS (3 total) - Expected: yellow
# ============================================================================

MOCK_YELLOW_1 = {
    "tool_url": "https://www.midjourney.com",
    "category": "image",
    "slug": "midjourney",
    "steps": [
        {"timestamp_ms": 0, "step": "navigate", "details": "Loading https://www.midjourney.com"},
        {"timestamp_ms": 2000, "step": "screenshot_initial", "details": "Saved to initial.png"},
        {"timestamp_ms": 3500, "step": "click_join_discord", "details": "Redirecting to Discord"},
        {"timestamp_ms": 20000, "step": "discord_auth", "details": "Authenticating with Discord"},
        {"timestamp_ms": 35000, "step": "join_newbies_channel", "details": "Joining Midjourney channel"},
        {"timestamp_ms": 50000, "step": "send_imagine_command", "details": "Sending /imagine prompt"},
        {"timestamp_ms": 140000, "step": "screenshot_after_action", "details": "Saved to result.png"}
    ],
    "observations": [
        "Page loaded successfully: https://www.midjourney.com",
        "Requires Discord account which adds friction",
        "Discord authentication took extra time",
        "Had to navigate through Discord server structure",
        "Image generation queue wait times vary",
        "Image quality is exceptional once generated",
        "Prompt syntax has learning curve",
        "Community channels noisy for new users"
    ],
    "errors": [
        {"type": "rate_limit", "message": "Rate limit warning appeared during testing", "timestamp_ms": 100000}
    ],
    "screenshots": [
        "/storage/screenshots/midjourney/initial.png",
        "/storage/screenshots/midjourney/discord.png",
        "/storage/screenshots/midjourney/result.png"
    ],
    "duration_ms": 420000,  # 7 minutes
    "exit_code": 0,
    "tested_at": datetime.utcnow().isoformat(),
    "container_id": "test_container_006",
    "expected_rating": "yellow"
}

MOCK_YELLOW_2 = {
    "tool_url": "https://github.com/AUTOMATIC1111/stable-diffusion-webui",
    "category": "image",
    "slug": "stable-diffusion-webui",
    "steps": [
        {"timestamp_ms": 0, "step": "navigate", "details": "Loading GitHub repo"},
        {"timestamp_ms": 2500, "step": "clone_repo", "details": "Cloning repository"},
        {"timestamp_ms": 45000, "step": "install_dependencies", "details": "Installing Python requirements"},
        {"timestamp_ms": 180000, "step": "download_model", "details": "Downloading base model"},
        {"timestamp_ms": 450000, "step": "start_webui", "details": "Starting web interface"},
        {"timestamp_ms": 500000, "step": "test_generation", "details": "Testing image generation"}
    ],
    "observations": [
        "Repository accessible and well-documented",
        "Requires Python 3.10+ environment setup",
        "Large model download required (4GB+)",
        "CUDA setup needed for GPU acceleration",
        "Installation process took significant time",
        "Multiple dependencies with version constraints",
        "Results are good once system is running",
        "Best suited for technical users"
    ],
    "errors": [
        {"type": "timeout", "message": "Initial model download timeout", "timestamp_ms": 200000},
        {"type": "warning", "message": "CUDA setup warnings for GPU", "timestamp_ms": 460000}
    ],
    "screenshots": [
        "/storage/screenshots/sd-webui/installation.png",
        "/storage/screenshots/sd-webui/interface.png",
        "/storage/screenshots/sd-webui/result.png"
    ],
    "duration_ms": 720000,  # 12 minutes
    "exit_code": 0,
    "tested_at": datetime.utcnow().isoformat(),
    "container_id": "test_container_007",
    "expected_rating": "yellow"
}

MOCK_YELLOW_3 = {
    "tool_url": "https://python.langchain.com",
    "category": "code",
    "slug": "langchain",
    "steps": [
        {"timestamp_ms": 0, "step": "navigate", "details": "Loading https://python.langchain.com"},
        {"timestamp_ms": 2000, "step": "read_docs", "details": "Reading documentation"},
        {"timestamp_ms": 60000, "step": "install_package", "details": "Installing langchain via pip"},
        {"timestamp_ms": 120000, "step": "resolve_dependencies", "details": "Resolving dependency conflicts"},
        {"timestamp_ms": 280000, "step": "run_example", "details": "Running quickstart example"},
        {"timestamp_ms": 350000, "step": "test_functionality", "details": "Testing chain execution"}
    ],
    "observations": [
        "Documentation is comprehensive but dense",
        "Many dependencies to install",
        "Version conflicts with other packages",
        "Examples work but require customization",
        "Learning curve steeper than expected",
        "Powerful capabilities for complex AI apps",
        "Better suited for experienced developers"
    ],
    "errors": [
        {"type": "warning", "message": "Deprecated API warnings in console", "timestamp_ms": 300000},
        {"type": "dependency", "message": "Version conflicts in dependencies", "timestamp_ms": 150000}
    ],
    "screenshots": [
        "/storage/screenshots/langchain/docs.png",
        "/storage/screenshots/langchain/installation.png",
        "/storage/screenshots/langchain/example.png"
    ],
    "duration_ms": 480000,  # 8 minutes
    "exit_code": 0,
    "tested_at": datetime.utcnow().isoformat(),
    "container_id": "test_container_008",
    "expected_rating": "yellow"
}

# ============================================================================
# RED RATINGS (2 total) - Expected: red
# ============================================================================

MOCK_RED_1 = {
    "tool_url": "https://broken-ai-tool.example.com",
    "category": "other",
    "slug": "broken-tool",
    "steps": [
        {"timestamp_ms": 0, "step": "navigate", "details": "Loading https://broken-ai-tool.example.com"},
        {"timestamp_ms": 3000, "step": "screenshot_initial", "details": "Saved to initial.png"},
        {"timestamp_ms": 5000, "step": "signup_click", "details": "Attempting to click signup"},
        {"timestamp_ms": 7000, "step": "signup_form", "details": "Attempting form fill"},
        {"timestamp_ms": 9000, "step": "submit_form", "details": "Form submission failed"}
    ],
    "observations": [
        "Landing page loaded but CSS was completely broken",
        "JavaScript errors flooding console",
        "Multiple 404 errors for missing resources",
        "Signup form had non-functional submit button",
        "Documentation link returned 404",
        "Page layout completely broken on mobile view"
    ],
    "errors": [
        {"type": "javascript", "message": "Cannot read property 'addEventListener' of null", "timestamp_ms": 4000},
        {"type": "network", "message": "Failed to load resource: net::ERR_NAME_NOT_RESOLVED", "timestamp_ms": 4500},
        {"type": "http", "message": "Form submission returned 500 Internal Server Error", "timestamp_ms": 8500},
        {"type": "general", "message": "Page became unresponsive after form submission", "timestamp_ms": 9500}
    ],
    "screenshots": [
        "/storage/screenshots/broken-tool/broken-css.png",
        "/storage/screenshots/broken-tool/console-errors.png",
        "/storage/screenshots/broken-tool/500-error.png"
    ],
    "duration_ms": 90000,  # 1.5 minutes
    "exit_code": 1,
    "tested_at": datetime.utcnow().isoformat(),
    "container_id": "test_container_009",
    "expected_rating": "red"
}

MOCK_RED_2 = {
    "tool_url": "https://vaporware-ai.example.com",
    "category": "other",
    "slug": "vaporware-ai",
    "steps": [
        {"timestamp_ms": 0, "step": "navigate", "details": "Loading https://vaporware-ai.example.com"},
        {"timestamp_ms": 2000, "step": "screenshot_initial", "details": "Saved to initial.png"},
        {"timestamp_ms": 3500, "step": "click_features", "details": "Clicking features link"},
        {"timestamp_ms": 5000, "step": "click_demo", "details": "Clicking demo link"},
        {"timestamp_ms": 6500, "step": "signup_click", "details": "Clicking signup button"}
    ],
    "observations": [
        "Landing page loads with marketing copy",
        "Signup button redirects to 'Coming Soon' page",
        "All feature pages return 404 errors",
        "Demo link is broken",
        "No actual product or service available",
        "Only landing page exists, no functionality",
        "Social media links go nowhere",
        "Appears to be vaporware or abandoned project"
    ],
    "errors": [
        {"type": "http", "message": "Feature pages return 404", "timestamp_ms": 4000},
        {"type": "http", "message": "Demo link broken - 404 Not Found", "timestamp_ms": 5500},
        {"type": "navigation", "message": "Signup redirects to coming soon page", "timestamp_ms": 7000},
        {"type": "general", "message": "No functional product found", "timestamp_ms": 8000}
    ],
    "screenshots": [
        "/storage/screenshots/vaporware/landing.png",
        "/storage/screenshots/vaporware/404-error.png",
        "/storage/screenshots/vaporware/coming-soon.png"
    ],
    "duration_ms": 180000,  # 3 minutes
    "exit_code": 0,  # Technical success but no product
    "tested_at": datetime.utcnow().isoformat(),
    "container_id": "test_container_010",
    "expected_rating": "red"
}

# ============================================================================
# All mock test logs with expected ratings
# ============================================================================

MOCK_TEST_LOGS = [
    MOCK_GREEN_1,
    MOCK_GREEN_2,
    MOCK_GREEN_3,
    MOCK_GREEN_4,
    MOCK_GREEN_5,
    MOCK_YELLOW_1,
    MOCK_YELLOW_2,
    MOCK_YELLOW_3,
    MOCK_RED_1,
    MOCK_RED_2,
]

# Expected distribution
EXPECTED_DISTRIBUTION = {
    "green": 5,
    "yellow": 3,
    "red": 2
}
