import asyncio
import csv
import json
import random
from playwright.async_api import async_playwright
from playwright_stealth import stealth_async

async def scrape_amazon(query='computer monitor', output_format='csv', max_pages=3):
    # Initial random delay to mimic human behavior
    await asyncio.sleep(random.uniform(3, 7))
    async with async_playwright() as p:
        try:
            # Launch browser with stealth
            browser = await p.chromium.launch(headless=False, args=['--disable-blink-features=AutomationControlled'])
            page = await browser.new_page(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                viewport={"width": 1280, "height": 720}
            )
            await stealth_async(page)

            # Load Amazon homepage
            print("Loading Amazon homepage...")
            await page.goto("https://www.amazon.com/", timeout=120000)
            await page.wait_for_load_state('networkidle')
            await asyncio.sleep(random.uniform(1, 3))  # Human-like pause after page load

            # Perform search with human-like typing
            print(f"Submitting search query: {query}...")
            await page.wait_for_selector('#twotabsearchtextbox', timeout=120000)
            search_box = await page.query_selector('#twotabsearchtextbox')
            
            # Simulate mouse movement to search box
            search_box_box = await search_box.bounding_box()
            if search_box_box:
                await page.mouse.move(
                    search_box_box['x'] + random.uniform(10, search_box_box['width'] - 10),
                    search_box_box['y'] + random.uniform(10, search_box_box['height'] - 10),
                    steps=random.randint(10, 20)
                )
                await page.mouse.click(
                    search_box_box['x'] + random.uniform(10, search_box_box['width'] - 10),
                    search_box_box['y'] + random.uniform(10, search_box_box['height'] - 10)
                )
            
            # Simulate typing the query character by character
            for char in query:
                await page.keyboard.type(char, delay=random.uniform(0.05, 0.2))
            await asyncio.sleep(random.uniform(0.5, 1.5))  # Pause before submitting

            # Simulate mouse movement to search button
            search_button = await page.query_selector('input[type="submit"]')
            if search_button:
                search_button_box = await search_button.bounding_box()
                if search_button_box:
                    await page.mouse.move(
                        search_button_box['x'] + random.uniform(10, search_button_box['width'] - 10),
                        search_button_box['y'] + random.uniform(10, search_button_box['height'] - 10),
                        steps=random.randint(10, 20)
                    )
                    await asyncio.sleep(random.uniform(0.3, 0.8))
                    await search_button.click()
            
            await page.wait_for_load_state('networkidle')
            await page.wait_for_selector('.s-main-slot .s-result-item', timeout=120000)
            print("Search results loaded.")

            products = []
            page_number = 1

            while page_number <= max_pages:
                print(f"Scraping page {page_number}...")
                initial_count = len(products)

                # Simulate human-like scrolling
                last_product_count = 0
                scroll_position = 0
                body_height = await page.evaluate("document.body.scrollHeight")
                while True:
                    # Scroll incrementally with random steps
                    scroll_step = random.randint(300, 800)
                    scroll_position += scroll_step
                    await page.evaluate(f"window.scrollTo(0, {scroll_position})")
                    await asyncio.sleep(random.uniform(1, 2.5))  # Random pause to mimic reading

                    product_elements = await page.query_selector_all('.s-main-slot .s-result-item[data-asin]:not([data-asin=""])')
                    current_product_count = len(product_elements)
                    print(f"Found {current_product_count} products on page {page_number}")
                    
                    # Check if we've reached the bottom or no new products are loaded
                    if scroll_position >= body_height or current_product_count == last_product_count:
                        break
                    last_product_count = current_product_count
                    body_height = await page.evaluate("document.body.scrollHeight")  # Update height in case of dynamic loading

                # Scrape products
                for product in product_elements:
                    try:
                        # Extract price
                        price_element = await product.query_selector('.a-price[data-a-size="xl"] .a-offscreen')
                        price = await price_element.inner_text() if price_element else "N/A"

                        # Extract title
                        title_element = await product.query_selector('h2 a span')
                        title = await title_element.inner_text() if title_element else "N/A"

                        # Extract brand
                        brand_elem = await product.query_selector('.puis-sponsored-label-text')
                        brand = "Amazon Basics" if brand_elem else (title.split(" ")[0] if title != "N/A" else "N/A")

                        # Extract rating
                        rating_element = await product.query_selector('i.a-icon-star-small span.a-icon-alt')
                        rating = await rating_element.inner_text() if rating_element else "N/A"

                        # Extract review count
                        review_element = await product.query_selector('.s-underline-text')
                        reviews = await review_element.inner_text() if review_element else "N/A"

                        # Extract amount sold last month
                        sold_last_month_element = await product.query_selector('.a-size-base.a-color-secondary')
                        sold_last_month = await sold_last_month_element.inner_text() if sold_last_month_element else "N/A"

                        products.append({
                            'Price': price,
                            'Title': title,
                            'Brand': brand,
                            'Rating': rating,
                            'Reviews': reviews,
                            'Amount Sold Last Month': sold_last_month
                        })
                    except Exception as e:
                        print(f"Error scraping product on page {page_number}: {e}")
                        continue

                print(f"Scraped {len(products) - initial_count} products from page {page_number}")

                # Navigate to next page with human-like interaction
                next_page = await page.query_selector('.s-pagination-next:not(.s-pagination-disabled)')
                if not next_page or page_number == max_pages:
                    print("No more pages to scrape or max pages reached.")
                    break

                try:
                    # Simulate mouse movement to next button
                    next_button_box = await next_page.bounding_box()
                    if next_button_box:
                        await page.mouse.move(
                            next_button_box['x'] + random.uniform(10, next_button_box['width'] - 10),
                            next_button_box['y'] + random.uniform(10, next_button_box['height'] - 10),
                            steps=random.randint(10, 20)
                        )
                        await asyncio.sleep(random.uniform(0.5, 1.5))
                        await next_page.click()
                        await page.wait_for_load_state('networkidle')
                        await page.wait_for_selector('.s-main-slot .s-result-item', timeout=120000)
                except Exception as e:
                    print(f"Navigation error on page {page_number + 1}: {e}")
                    next_url = await next_page.get_attribute('href')
                    if next_url:
                        await page.goto(f"https://www.amazon.com{next_url}", timeout=120000)
                        await page.wait_for_load_state('networkidle')
                        await page.wait_for_selector('.s-main-slot .s-result-item', timeout=120000)
                    else:
                        print("Fallback navigation failed.")
                        break

                page_number += 1

            # Save output
            if output_format == 'csv':
                with open(f'{query}_products.csv', 'w', newline='', encoding='utf-8') as csvfile:
                    fieldnames = ['Price', 'Title', 'Brand', 'Rating', 'Reviews', 'Amount Sold Last Month']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    for product in products:
                        writer.writerow(product)
                print(f"Scraped {len(products)} products. Data saved to {query}_products.csv")
            elif output_format == 'json':
                with open(f'{query}_products.json', 'w', encoding='utf-8') as jsonfile:
                    json.dump(products, jsonfile, indent=4)
                print(f"Scraped {len(products)} products. Data saved to {query}_products.json")

        except Exception as e:
            print(f"An error occurred: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape_amazon(query="computer monitor", output_format="csv", max_pages=3))
