import asyncio
import argparse
from amazon_bot_script.scraper.scraper import scrape_amazon

def parse_arguments():
    parser = argparse.ArgumentParser(description="Amazon Scraper")
    parser.add_argument("--query", default="Kitchen Fidges", help="Search query for Amazon")
    parser.add_argument("--pages", type=int, default=10, help="Number of pages to scrape")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode")
    return parser.parse_args()

async def main():
    args = parse_arguments()
    results = await scrape_amazon(args.query, args.pages, headless=args.headless)
    print(f"Scraped {len(results)} products")

if __name__ == "__main__":
    asyncio.run(main())