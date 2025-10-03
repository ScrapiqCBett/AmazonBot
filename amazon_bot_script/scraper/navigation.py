# navigation.py
import time
from loguru import logger  # Fixed import from logpro to loguru
import asyncio
import random
from ..config.settings import (  # Fixed relative import
    TIMING,
    INTERACTION,
    SECURITY,
    get_random_viewport
)

# Get settings from the new config structure
TYPING_DELAY_RANGE = TIMING['typing']
PAUSE_RANGE = TIMING['between_actions']
SCROLL_PAUSE_RANGE = TIMING['scroll_pause']
SCROLL_STEP_RANGE = INTERACTION['scroll_step']
ELEMENT_TIMEOUT = INTERACTION['element_timeout'] * 1000  # Convert to milliseconds
MOUSE_MOVEMENT_STEPS = INTERACTION['mouse_movements']
CAPTCHA_SOLVE_TIMEOUT = TIMING['captcha_timeout']
MAX_CAPTCHA_ATTEMPTS = SECURITY['max_captcha_attempts']


async def detect_and_handle_captcha(page) -> bool:  # Added return type hint
    """Detect and handle CAPTCHA challenges with explicit return"""
    try:
        captcha_selectors = [
            'iframe[src*="captcha"]',
            '#captchacharacters',
            'form[action*="verify"]'
        ]

        for selector in captcha_selectors:
            if await page.query_selector(selector):
                logger.warning("CAPTCHA detected")
                await page.screenshot(path=f"{SECURITY['captcha_screenshot_path']}captcha_{int(time.time())}.png")
                return True
        return False
    except Exception as e:
        logger.error(f"CAPTCHA detection failed: {str(e)}")
        return False


async def navigate_to_search(page, query) -> bool:  # Added return type hint
    """Navigate to search results with explicit returns"""
    for attempt in range(MAX_CAPTCHA_ATTEMPTS + 1):
        try:
            if attempt % 2 == 0:
                url = f"https://www.amazon.com/s?k={query.replace(' ', '+')}"
            else:
                url = "https://www.amazon.com"

            await page.goto(url, timeout=ELEMENT_TIMEOUT)

            if "amazon.com/s?" not in page.url:
                search_box = await page.wait_for_selector(
                    "#twotabsearchtextbox",
                    timeout=ELEMENT_TIMEOUT
                )
                await search_box.fill(query)
                await asyncio.sleep(random.uniform(*TYPING_DELAY_RANGE))
                await page.click("#nav-search-submit-button")

            if await detect_and_handle_captcha(page):
                logger.info(f"Waiting {CAPTCHA_SOLVE_TIMEOUT}s for CAPTCHA solve")
                await page.wait_for_timeout(CAPTCHA_SOLVE_TIMEOUT * 1000)
                continue

            await page.wait_for_selector('[data-asin]', timeout=ELEMENT_TIMEOUT)
            return True  # Explicit return

        except Exception as e:
            logger.error(f"Attempt {attempt + 1} failed: {str(e)}")
            if attempt == MAX_CAPTCHA_ATTEMPTS:
                return False  # Explicit return
            await asyncio.sleep(random.uniform(*PAUSE_RANGE))
    return False  # Explicit return


async def paginate(page) -> bool:  # Added return type hint
    """Paginate through results with explicit returns"""
    for attempt in range(INTERACTION['max_attempts']):
        try:
            next_btn = await page.query_selector('a.s-pagination-next:not(.s-pagination-disabled)')
            if not next_btn:
                return False  # Explicit return

            current_url = page.url
            await next_btn.click()
            await page.wait_for_function(
                f'window.location.href !== "{current_url}"',
                timeout=ELEMENT_TIMEOUT
            )

            if await detect_and_handle_captcha(page):
                return False  # Explicit return

            await page.wait_for_selector('[data-asin]', timeout=ELEMENT_TIMEOUT)
            return True  # Explicit return

        except Exception as e:
            logger.error(f"Pagination attempt {attempt + 1} failed: {str(e)}")
            if attempt == INTERACTION['max_attempts'] - 1:
                return False  # Explicit return
            await asyncio.sleep(random.uniform(*PAUSE_RANGE))
    return False  # Explicit return


async def human_like_scroll(page) -> None:  # Added return type hint
    """Realistic scrolling behavior"""
    viewport = await page.evaluate("""() => {
        return { height: window.innerHeight, width: window.innerWidth }
    }""")

    scroll_pos = 0
    total_height = await page.evaluate("document.body.scrollHeight")

    while scroll_pos < total_height:
        step = random.randint(
            int(viewport['height'] * 0.3),
            int(viewport['height'] * 0.8)
        )
        scroll_pos = min(scroll_pos + step, total_height)

        if random.random() < 0.15:
            scroll_pos = max(0, scroll_pos - int(step * 0.4))

        await page.evaluate(f"window.scrollTo(0, {scroll_pos})")
        await asyncio.sleep(random.uniform(*SCROLL_PAUSE_RANGE))
        total_height = await page.evaluate("document.body.scrollHeight")

    for _ in range(MOUSE_MOVEMENT_STEPS):
        x = random.randint(0, viewport['width'] - 1)
        y = random.randint(0, viewport['height'] - 1)
        await page.mouse.move(x, y)
        await asyncio.sleep(random.uniform(0.1, 0.3))