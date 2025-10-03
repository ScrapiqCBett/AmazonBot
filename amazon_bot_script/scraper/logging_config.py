import sys
from loguru import logger

LOG_LEVEL_CONSOLE = "INFO"  # Default to INFO to reduce verbosity in production


def preprocess_record(record):
    # Set default values for extra fields
    record["extra"].setdefault("query", "N/A")
    record["extra"].setdefault("page", "N/A")
    record["extra"].setdefault("error", "N/A")

    # Handle nested extra dictionaries (seen in previous logs)
    if "extra" in record["extra"]:
        nested_error = record["extra"]["extra"].get("error", "N/A")
        record["extra"]["error"] = nested_error
        del record["extra"]["extra"]

    # Prevent logging unnecessary debug information about scroll positions
    if "scroll" in record["message"] or "mouse" in record["message"]:
        return None  # Suppress these logs

    return record


def setup_logging(log_level=LOG_LEVEL_CONSOLE):
    logger.remove()  # Remove default handler

    logger.add(
        sys.stdout,
        level=log_level,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
            "<level>{level:<8}</level> | "
            "<cyan>{extra[query]:<20}</cyan> | "
            "<yellow>{extra[page]:<5}</yellow> | "
            "<red>{extra[error]:<50}</red> | "
            "{message}"
        ),
        filter=preprocess_record,
        catch=True
    )


# Initialize logging
setup_logging()

# Now, the script will log with the refined log format and suppress unnecessary scroll/mouse movement logs
