# reddit-post-scraper

Reddit search-results scraper with headless Chrome — exports post titles to a timestamped CSV file.

## Features

- Headless Chrome via Selenium (no browser window required)
- Accepts any Reddit search query as a CLI argument
- Configurable scroll count to control how many posts are loaded
- Deduplicates titles automatically
- Exports results to a timestamped CSV (`reddit_posts_YYYYMMDD_HHMMSS.csv`)
- Skips subreddit (`r/`) and user (`u/`) links — post titles only

## Prerequisites

- Python 3.9 or higher
- Google Chrome installed on the host machine

## Installation

```bash
git clone https://github.com/sungurkeremgezergun/reddit-post-scraper.git
cd reddit-post-scraper
pip install -r requirements.txt
```

## Usage

```bash
python main.py --query "your search" --scroll-count 20
```

### Arguments

| Argument | Required | Default | Description |
|---|---|---|---|
| `--query` | Yes | — | Search term to pass to Reddit |
| `--scroll-count` | No | 15 | Number of page scrolls to perform |

### Examples

```bash
# Basic search
python main.py --query "3d printer"

# More results with higher scroll count
python main.py --query "mechanical keyboard" --scroll-count 30
```

## Output

Each run produces a CSV file in the working directory:

```
reddit_posts_20260511_143022.csv
```

The file contains a single column `post_title` with one post title per row.

## Known Limitations

- Reddit UI changes (class names, element structure) can break selectors without notice. If scraping stops working, inspect the current DOM and update `POST_SELECTORS` in `main.py`.
- No rate limiting or request throttling beyond fixed sleep intervals. Heavy use may trigger Reddit's bot detection.
- Headless Chrome fingerprint may be detected by Reddit's anti-automation measures.

## Security Note

`webdriver-manager` downloads a matching ChromeDriver binary at runtime from the official ChromeDriver distribution. Verify your network policy allows outbound access to `chromedriver.storage.googleapis.com` or its current mirror.

## License

MIT License. See [LICENSE](LICENSE) for details.
