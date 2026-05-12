import argparse
import csv
import datetime
import logging
import time
import urllib.parse

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from webdriver_manager.chrome import ChromeDriverManager

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
BASE_URL = "https://www.reddit.com/search/"
INITIAL_WAIT_SECONDS = 5
SCROLL_PAUSE_SECONDS = 3
DEFAULT_SCROLL_COUNT = 15

POST_SELECTORS = [
    "shreddit-post h1",
    "shreddit-post h3",
    "a[data-click-id='body'] h3",
    "[data-testid='post-title']",
    "._eYtD2XCVieq6emjKBH3m",
    ".fSUkRY",
    ".DM1zDq",
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape Reddit search results and export post titles to CSV."
    )
    parser.add_argument(
        "--query",
        required=True,
        help="Search query to pass to Reddit (e.g. '3d printer').",
    )
    parser.add_argument(
        "--scroll-count",
        type=int,
        default=DEFAULT_SCROLL_COUNT,
        help=f"Number of times to scroll down to load more posts (default: {DEFAULT_SCROLL_COUNT}).",
    )
    return parser.parse_args()


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------
def build_driver() -> webdriver.Chrome:
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36"
    )
    return webdriver.Chrome(
        service=ChromeService(ChromeDriverManager().install()),
        options=chrome_options,
    )


# ---------------------------------------------------------------------------
# Scraping
# ---------------------------------------------------------------------------
def build_url(query: str) -> str:
    params = {"q": query, "gl": "en"}
    return BASE_URL + "?" + urllib.parse.urlencode(params)


def scrape_titles(driver: webdriver.Chrome, scroll_count: int) -> list[str]:
    seen: set[str] = set()
    titles: list[str] = []

    for i in range(scroll_count):
        logger.info("Scroll %d/%d", i + 1, scroll_count)

        for selector in POST_SELECTORS:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    title_text = element.text.strip()
                    if (
                        title_text
                        and len(title_text) > 5
                        and title_text not in seen
                        and not title_text.startswith(("r/", "u/"))
                    ):
                        logger.info("Found title: %s", title_text)
                        seen.add(title_text)
                        titles.append(title_text)
            except (NoSuchElementException, StaleElementReferenceException):
                logger.debug("Element not found or stale for selector: %s", selector)
            except Exception:
                logger.debug("Unexpected error for selector: %s", selector, exc_info=True)

        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(SCROLL_PAUSE_SECONDS)

    return titles


# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------
def export_csv(titles: list[str]) -> str:
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"reddit_posts_{timestamp}.csv"
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["post_title"])
        for title in titles:
            writer.writerow([title])
    return filename


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main() -> None:
    args = parse_args()

    url = build_url(args.query)
    logger.info("Starting browser...")
    driver = build_driver()

    try:
        logger.info("Opening Reddit search: %s", url)
        driver.get(url)
        time.sleep(INITIAL_WAIT_SECONDS)

        logger.info("Scrolling page %d times...", args.scroll_count)
        titles = scrape_titles(driver, args.scroll_count)

        logger.info("Total titles collected: %d", len(titles))
        for t in titles:
            print(t)

        filename = export_csv(titles)
        logger.info("Results saved to '%s' (%d titles).", filename, len(titles))

    finally:
        driver.quit()
        logger.info("Browser closed.")


if __name__ == "__main__":
    main()
