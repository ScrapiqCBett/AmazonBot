Amazon Scraping Bot

An automated Amazon scraping bot built with Python and Playwright to extract product details such as pricing, ratings, availability, and metadata.
Designed with human-like browsing behavior, retry logic, and export support for structured data analysis.

For educational and research purposes only.

Features

Product Data Extraction

Product title

Price (current & listed)

Ratings and review count

Availability / stock status

Product URL and ASIN (when available)

Human-Like Scraping Behavior

Randomized scrolling and delays

Headless or visible browser mode

Mimics real user interaction patterns

Resilience and Stability

Retry logic for failed requests

Graceful error handling

Automatic skips for unavailable or blocked pages

Data Export

CSV export for analytics workflows

JSON export for APIs or pipelines

Automation Ready

Configurable scraping limits

Easy integration into ETL or data collection pipelines

Tech Stack

Language: Python 3.10+

Browser Automation: Playwright

Async Execution: asyncio

Data Handling: csv, json

Logging: built-in logging module

Project Structure
amazon-scraper/
├── scraper.py              # Main scraping logic
├── config.json             # Scraper configuration
├── requirements.txt        # Dependencies
├── output/
│   ├── products.csv        # Scraped data (CSV)
│   └── products.json       # Scraped data (JSON)
├── logs/
│   └── scraper.log         # Execution logs
└── README.md

Installation

Clone the repository:

git clone https://github.com/your-username/amazon-scraper.git
cd amazon-scraper


Create and activate a virtual environment:

python -m venv .venv
source .venv/bin/activate   # macOS/Linux
.venv\Scripts\Activate.ps1  # Windows


Install dependencies:

pip install -r requirements.txt
playwright install

Usage

Configure scraping options in config.json:

{
  "headless": true,
  "delay_range": [2, 5],
  "max_pages": 10,
  "retry_attempts": 3,
  "output_format": ["csv", "json"]
}


Run the scraper:

python scraper.py


Scraped data will be saved in the output/ directory.

Output Fields

Each scraped product includes:

Field	Description
title	Product name
price	Current listed price
rating	Average rating
review_count	Number of reviews
availability	Stock status
product_url	Amazon product link
Use Cases

Market research and price monitoring

Competitive product analysis

Data collection for analytics projects

Learning browser automation with Playwright

Notes on Responsible Use

Respect Amazon’s Terms of Service

Avoid aggressive scraping or high request volumes

Use delays and limits responsibly

Do not scrape private or restricted content

License

This project is licensed under the MIT License.
Free for personal and educational use.

Author

Rajab Cheruiyot Bett
Data Analyst | Automation & Data Collection
GitHub: https://github.com/rajab-bett-analytics
