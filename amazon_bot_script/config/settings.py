# settings.py - Comprehensive configuration for Amazon scraper
import random
from fake_useragent import UserAgent
from typing import Dict, List, Tuple

# ======================
# BROWSER CONFIGURATION
# ======================
ua = UserAgent()

# User Agent Rotation
USER_AGENTS: List[str] = [
    ua.chrome,
    ua.firefox,
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36",
    # Add 6+ more modern user agents
] * 2  # Double the list for more rotation options

# Viewport Settings
VIEWPORT: Dict[str, int] = {
    "min_width": 1200,
    "max_width": 1920,
    "min_height": 600,
    "max_height": 1080
}

# Browser Fingerprinting
WEBGL: Dict[str, str] = {
    "vendor": "Google Inc. (NVIDIA)",
    "renderer": "ANGLE (NVIDIA, NVIDIA GeForce RTX 3080 Direct3D11 vs_5_0 ps_5_0, D3D11)"
}

# ======================
# TIMING CONFIGURATION
# ======================
TIMING: Dict[str, Tuple[float, float]] = {
    "initial_delay": (5, 10),      # Before first action
    "typing": (0.08, 0.25),        # Between keystrokes
    "page_load": (1, 3),           # After page loads
    "between_actions": (0.5, 2.5), # General pauses
    "scroll_pause": (0.3, 1.8),    # Between scrolls
    "captcha_timeout": 120         # Seconds to wait for manual CAPTCHA solve
}

# ======================
# INTERACTION SETTINGS
# ======================
INTERACTION: Dict[str, any] = {
    "scroll_step": (200, 800),     # Pixels per scroll
    "mouse_movements": 15,         # Movements per page
    "element_timeout": 45,         # Seconds to wait for elements
    "max_attempts": 3,             # Retry attempts for actions
    "random_click_offset": 10      # Pixel offset for clicks
}

# ======================
# SECURITY & CAPTCHA
# ======================
SECURITY: Dict[str, any] = {
    "blocked_resources": [
        "google-analytics.com",
        "doubleclick.net",
        "amazon-adsystem.com",
        "ssl-images-amazon.com",
        "c.amazon-adsystem.com"
    ],
    "max_captcha_attempts": 2,
    "captcha_screenshot_path": "captchas/",
    "stealth_js": """
    delete navigator.__proto__.webdriver;
    Object.defineProperty(navigator, 'platform', {get: () => 'Win32'});
    Object.defineProperty(screen, 'width', {get: () => window.innerWidth});
    """
}

# ======================
# LOGGING CONFIGURATION
# ======================
LOGGING: Dict[str, any] = {
    "file": "logs/scraper.log",
    "max_size": 5 * 1024 * 1024,   # 5MB
    "backup_count": 3,
    "levels": {
        "file": "DEBUG",
        "console": "INFO"
    },
    "format": "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}"
}

# ======================
# PROXY CONFIGURATION
# ======================
PROXY: Dict[str, str] = None  # Example: {"server": "http://user:pass@proxy:port"}

# Helper function to get random viewport dimensions
def get_random_viewport() -> Dict[str, int]:
    return {
        "width": random.randint(VIEWPORT["min_width"], VIEWPORT["max_width"]),
        "height": random.randint(VIEWPORT["min_height"], VIEWPORT["max_height"])
    }

# ======================
# EXPORT CONSTANTS FOR SCRAPER
# ======================

# Timing Constants
INITIAL_DELAY_RANGE = TIMING["initial_delay"]
TYPING_DELAY_RANGE = TIMING["typing"]
PAUSE_RANGE = TIMING["between_actions"]
SCROLL_PAUSE_RANGE = TIMING["scroll_pause"]
ELEMENT_TIMEOUT = INTERACTION["element_timeout"]

# Interaction Constants
SCROLL_STEP_RANGE = INTERACTION["scroll_step"]
MOUSE_MOVEMENT_STEPS = INTERACTION["mouse_movements"]
