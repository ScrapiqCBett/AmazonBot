import csv
import json
from pathlib import Path
from datetime import datetime

DEFAULT_FIELDS_ORDER = [
    "ASIN", "Title", "Brand", "Screen Size", "Resolution", "Original Price",
    "Discount", "Price", "Rating", "Reviews", "Availability", "Sold Last Month",
    "Image URL", "About This Item", "URL"
]

async def save_output(products: list, query: str, output_format: str = "json"):
    """Save scraped products to file in specified format with ALL fields preserved."""

    try:
        if not products:
            print("No products to save!")
            return

        # Sanitize filename and add timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        sanitized_query = "".join(c if c.isalnum() else "_" for c in query)
        filename = f"amazon_{sanitized_query}_{timestamp}"

        # Determine actual fields from data
        actual_fields = {
            field for product in products
            for field in product.keys()
        }

        # Keep known fields in order, add any unknown extras to the end
        fieldnames = [f for f in DEFAULT_FIELDS_ORDER if f in actual_fields]
        extra_fields = sorted(actual_fields - set(DEFAULT_FIELDS_ORDER))
        fieldnames += extra_fields

        # JSON output
        if output_format == "json":
            json_path = Path(f"{filename}.json")
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(products, f, indent=2, ensure_ascii=False)
            print(f"✅ Saved {len(products)} products to {json_path}")

        # CSV output
        elif output_format == "csv":
            csv_path = Path(f"{filename}.csv")
            with open(csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for product in products:
                    row = {field: product.get(field, "") for field in fieldnames}
                    writer.writerow(row)
            print(f"✅ Saved {len(products)} products to {csv_path}")
            print(f"📊 Columns: {', '.join(fieldnames)}")

        else:
            raise ValueError(f"Invalid format: {output_format}. Use 'json' or 'csv'")

    except Exception as e:
        error_file = Path(f"ERROR_{datetime.now().strftime('%H%M%S')}.txt")
        error_file.write_text(f"Error saving {output_format}:\n{str(e)}\n\nData:\n{str(products[:2])}")
        print(f"❌ Failed to save! Error details saved to {error_file}")
