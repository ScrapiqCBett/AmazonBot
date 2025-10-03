from loguru import logger
from playwright.async_api import async_playwright
import random
from ..config.settings import USER_AGENTS  # Add this to your settings.py


async def init_browser(playwright, headless=False):
    """Initialize a stealth browser instance with CAPTCHA prevention measures"""
    logger.info("Launching browser with anti-detection settings")

    # Randomize browser fingerprints
    user_agent = random.choice(USER_AGENTS)
    viewport_width = random.randint(1200, 1920)
    viewport_height = random.randint(800, 1080)

    browser = await playwright.chromium.launch(
        headless=headless,
        args=[
            '--disable-blink-features=AutomationControlled',
            '--disable-infobars',
            f'--window-size={viewport_width},{viewport_height}',
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--disable-web-security'
        ]
    )

    context = await browser.new_context(
        user_agent=user_agent,
        viewport={"width": viewport_width, "height": viewport_height},
        locale="en-US",
        timezone_id="America/New_York",
        permissions=["geolocation"],
        color_scheme="light",
        http_credentials=None,
        proxy=None,  # Configure in settings.py if needed
        # Enable stealth JS injection
        java_script_enabled=True,
        bypass_csp=True
    )

    # Block trackers and ads
    await context.route("**/*.{google-analytics.com,doubleclick.net,gstatic.com}**", lambda route: route.abort())
    await context.route("**/*.{png,jpg,jpeg,gif,webp}",
                        lambda route: route.abort() if random.random() > 0.7 else route.continue_())

    # Add anti-detection scripts
    await context.add_init_script("""
        delete navigator.__proto__.webdriver;
        delete navigator.__proto__.plugins;
        delete navigator.__proto__.languages;
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3] });
        Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
        window.chrome = { runtime: {}, app: { isInstalled: false } };
        Object.defineProperty(screen, 'width', { get: () => window.innerWidth });
    """)

    page = await context.new_page()

    # Set random mouse position
    await page.mouse.move(
        random.randint(100, viewport_width - 100),
        random.randint(100, viewport_height - 100)
    )

    return browser, page, context


async def close_browser(browser, context):
    """Properly close browser with cleanup"""
    try:
        await context.clear_cookies()
        await context.close()
        await browser.close()
        logger.info("Browser closed successfully")
    except Exception as e:
        logger.error(f"Error closing browser: {str(e)}")
        raise