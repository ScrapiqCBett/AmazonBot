# Amazon Product Scraper

A professional Python script to scrape Amazon product data with advanced anti-detection and detailed logging.

## Features
- Scrapes comprehensive product details (ASIN, Title, Brand, Price, Discount, etc.).
- Supports CSV and JSON output.
- Uses `playwright-stealth` and custom techniques to avoid detection.
- Detailed logging to `logs/scraper.log` with rotation.
- Optional proxy support for IP rotation.

## Setup
1. **Install Python 3.8+**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt