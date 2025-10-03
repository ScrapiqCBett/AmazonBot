import asyncio
import random
import re
import functools
from playwright.async_api import async_playwright
from loguru import logger as default_logger
from .browser import init_browser, close_browser
from .navigation import navigate_to_search, paginate, human_like_scroll
from .output import save_output
from ..config.settings import INITIAL_DELAY_RANGE, ELEMENT_TIMEOUT, TYPING_DELAY_RANGE, PAUSE_RANGE, SCROLL_STEP_RANGE, MOUSE_MOVEMENT_STEPS, SCROLL_PAUSE_RANGE

# === CLEANING FUNCTIONS ===

def clean_text(text):
    if not text or text == "N/A":
        return text
    return re.sub(r'[â€Â“”]', '', text.replace('\xa0', ' ')).strip()

def format_about_section(text):
    bullets = re.split(r'[\n\u2022\-\u2013]+', text)
    bullets = [clean_text(b).strip() for b in bullets if b.strip()]
    return '\n\u2022 ' + '\n\u2022 '.join(bullets) if bullets else "N/A"

# === RETRY DECORATOR ===

def async_retry(max_attempts=3, delay=2, backoff=2, exceptions=(Exception,), logger=None):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            current_delay = delay
            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    if logger:
                        logger.warning(f"{func.__name__} failed on attempt {attempt}: {e}")
                    if attempt == max_attempts:
                        raise
                    await asyncio.sleep(current_delay)
                    current_delay *= backoff
        return wrapper
    return decorator

# === MAIN SCRAPE FUNCTION ===

async def scrape_amazon(query, max_pages, logger=None, output_format="csv", headless=False):
    logger = logger or default_logger
    logger.info("Starting scrape for query: {}", query)

    async with async_playwright() as playwright:
        browser, page, context = await init_browser(playwright, headless)
        results = []

        try:
            await safe_navigate_to_search(page, query, logger)

            for page_num in range(1, max_pages + 1):
                logger.info("Scraping page {}", page_num)

                if await detect_captcha(page, query, logger):
                    logger.warning("CAPTCHA detected, skipping page {}", page_num)
                    continue

                await human_like_scroll(page)

                await safe_extract_page_data(page, page_num, results, logger)

                if page_num < max_pages:
                    success = await safe_paginate(page, logger)
                    if not success:
                        logger.info("No more pages to paginate after page {}", page_num)
                        break
                    await human_like_scroll(page)

            await save_output(results, query, output_format)

        except Exception as e:
            logger.error("Scraping failed: {}", str(e))
            html = await page.content()
            with open("error_page.html", "w", encoding="utf-8") as f:
                f.write(html)
            raise
        finally:
            await close_browser(browser, context)

    logger.info("Scrape complete, collected {} products", len(results))
    return results

# === SAFE WRAPPERS ===

@async_retry(max_attempts=3, delay=2, backoff=2, logger=default_logger)
async def safe_navigate_to_search(page, query, logger):
    await navigate_to_search(page, query)

@async_retry(max_attempts=3, delay=2, backoff=2, logger=default_logger)
async def safe_paginate(page, logger):
    return await paginate(page)

@async_retry(max_attempts=3, delay=2, backoff=2, logger=default_logger)
async def safe_extract_page_data(page, page_num, results, logger):
    await page.wait_for_load_state('domcontentloaded', timeout=15000)
    await page.wait_for_selector('div.s-result-item[data-asin]', timeout=15000)
    products = await page.query_selector_all('div.s-result-item[data-asin]')
    logger.info("Found {} products on page {}", len(products), page_num)

    skipped_count = 0
    processed_count = 0
    detail_page = await page.context.new_page()
    try:
        for product in products:
            title_elem = await get_product_link(product, logger)
            if not title_elem:
                asin = await product.get_attribute('data-asin') or "N/A"
                if skipped_count == 0 and asin != "N/A":
                    html = await product.inner_html()
                    safe_asin = re.sub(r'[^a-zA-Z0-9]', '_', asin)
                    with open(f"skipped_page_{page_num}_asin_{safe_asin}.html", "w", encoding="utf-8") as f:
                        f.write(html)
                logger.debug(f"Skipping item with ASIN {asin} on page {page_num}")
                skipped_count += 1
                continue
            data = await extract_product_data(product, page, logger, detail_page)
            if data:
                results.append(data)
                processed_count += 1
    finally:
        await detail_page.close()

    logger.info(f"Processed {processed_count} products, skipped {skipped_count} on page {page_num}")
    if skipped_count == len(products):
        logger.error(f"No valid products found on page {page_num}. Saving page HTML.")
        html = await page.content()
        with open(f"failed_page_{page_num}.html", "w", encoding="utf-8") as f:
            f.write(html)

# === CAPTCHA DETECTION ===

async def detect_captcha(page, query, logger):
    captcha_indicators = [
        'form[action*="/errors/validateCaptcha"]',
        'div.a-box-inner h4.a-alert-heading',
        'img[src*="captcha"]',
        'div#gateway-error'
    ]
    for selector in captcha_indicators:
        element = await page.query_selector(selector)
        if element:
            logger.warning("CAPTCHA detected, pausing for manual resolution")
            await page.wait_for_timeout(30000)
            if await page.query_selector(selector):
                html = await page.content()
                with open("captcha_page.html", "w", encoding="utf-8") as f:
                    f.write(html)
                return True
    return False

# === LINK DETECTION ===

async def get_product_link(product, logger):
    selectors = [
        'a.a-link-normal.s-line-clamp-2',
        'a.a-link-normal.s-no-outline',
        'div.s-title-instructions-style h2 a',
        'a.a-link-normal[href*="/dp/"]',
        'a.a-link-normal'
    ]
    try:
        await product.wait_for_selector('a[href]', timeout=3000)
    except Exception:
        return None

    for selector in selectors:
        elem = await product.query_selector(selector)
        if elem and await elem.get_attribute('href'):
            return elem
    return None

# === DATA EXTRACTION ===

async def extract_product_data(product, page, logger, detail_page):
    try:
        asin = await product.get_attribute('data-asin') or "N/A"
        url_elem = await get_product_link(product, logger)
        href = await url_elem.get_attribute('href') if url_elem else None
        url = f"https://www.amazon.com{href}" if href and href.startswith('/') else "N/A"
        if url == "N/A":
            logger.warning(f"Skipping product with ASIN {asin}: Invalid URL")
            return None

        title_elem = await product.query_selector('h2 a span')
        title = (await title_elem.inner_text()).strip() if title_elem else "N/A"
        price_elem = await product.query_selector('.a-price[data-a-size="xl"] .a-offscreen')
        price = (await price_elem.inner_text()).strip() if price_elem else "N/A"
        image_elem = await product.query_selector('img.s-image')
        image_url = await image_elem.get_attribute('src') if image_elem else "N/A"

        try:
            await detail_page.goto(url, timeout=30000)
            await detail_page.wait_for_load_state('domcontentloaded', timeout=15000)
        except Exception as e:
            logger.error(f"Failed to navigate to {url} for ASIN {asin}: {str(e)}")
            html = await detail_page.content()
            safe_asin = re.sub(r'[^a-zA-Z0-9]', '_', asin)
            with open(f"failed_detail_{safe_asin}.html", "w", encoding="utf-8") as f:
                f.write(html)
            return None

        if title == "N/A":
            title_elem = await detail_page.query_selector('#productTitle')
            title = (await title_elem.inner_text()).strip() if title_elem else "N/A"

        brand_elem = await detail_page.query_selector('tr.po-brand td.a-span9 span')
        brand = (await brand_elem.inner_text()).strip() if brand_elem else (title.split(" ")[0] if title != "N/A" else "N/A")

        if price == "N/A":
            price_elem = await detail_page.query_selector('#corePriceDisplay_desktop_feature_div .a-offscreen')
            price = (await price_elem.inner_text()).strip() if price_elem else "N/A"

        orig_price_elem = await detail_page.query_selector('#corePriceDisplay_desktop_feature_div .a-text-price .a-offscreen')
        original_price = (await orig_price_elem.inner_text()).strip() if orig_price_elem else "N/A"
        discount = calculate_discount(price, original_price)

        rating_elem = await detail_page.query_selector('i.a-icon-star span.a-icon-alt')
        rating = (await rating_elem.inner_text()).strip() if rating_elem else "N/A"
        review_elem = await detail_page.query_selector('#acrCustomerReviewText')
        reviews = (await review_elem.inner_text()).strip() if review_elem else "N/A"
        availability_elem = await detail_page.query_selector('#availability span')
        availability = (await availability_elem.inner_text()).strip() if availability_elem else "In Stock"

        sold_elem = await product.query_selector('.a-size-base.a-color-secondary')
        sold_text = (await sold_elem.inner_text()).strip() if sold_elem else ""
        sold_last_month = sold_text if "bought" in sold_text.lower() else "N/A"

        about_elems = await detail_page.query_selector_all('#feature-bullets ul.a-unordered-list li span.a-list-item')
        about_items = [await el.inner_text() for el in about_elems]
        about_items = [item.strip() for item in about_items if item.strip()]
        about_count = len(about_items)
        about_text = "\n".join(about_items)

        screen_elem = await detail_page.query_selector('tr.po-display\\.size td.a-span9 span')
        screen_size = (await screen_elem.inner_text()).strip() if screen_elem else "N/A"

        resolution_elem = await detail_page.query_selector('tr.po-resolution td.a-span9 span')
        resolution = (await resolution_elem.inner_text()).strip() if resolution_elem else "N/A"

        logger.info(f"Extracted ASIN {asin}")

        return {
            'ASIN': asin,
            'Title': clean_text(title),
            'Brand': clean_text(brand),
            'Screen Size': clean_text(screen_size),
            'Resolution': clean_text(resolution),
            'Original Price': clean_text(original_price),
            'Discount': clean_text(discount),
            'Price': clean_text(price),
            'Rating': clean_text(rating),
            'Reviews': clean_text(reviews),
            'Availability': clean_text(availability),
            'Sold Last Month': clean_text(sold_last_month),
            'Image URL': image_url,
            'About This Item': format_about_section(about_text) + f"\n\n({about_count} bullet points)",
            'URL': url
        }

    except Exception as e:
        logger.error(f"Error extracting product with ASIN {asin}: {str(e)}")
        return None

# === DISCOUNT UTILITY ===

def calculate_discount(price, original_price):
    try:
        if price == "N/A" or original_price == "N/A":
            return "N/A"
        price_val = float(price.replace('$', '').replace(',', ''))
        orig_price_val = float(original_price.replace('$', '').replace(',', ''))
        if orig_price_val > price_val:
            return f"{((orig_price_val - price_val) / orig_price_val * 100):.2f}%"
        return "0%"
    except Exception:
        return "N/A"
