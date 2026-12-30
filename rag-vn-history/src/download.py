"""Step 1: download Wikipedia articles as text (including tables) into data/raw."""
import time
from datetime import date
from urllib.parse import quote

import requests
import yaml
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src.config import RAW_DATA_DIR, SOURCES_FILE
from src.html_to_text import html_to_text

API_URL = "https://vi.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "rag-study-script/0.1"}
DELAY_SECONDS = 5  # pause between articles; Wikipedia rate-limits fast clients

# On 429, wait as long as the Retry-After header asks
session = requests.Session()
session.mount("https://", HTTPAdapter(max_retries=Retry(total=5, status_forcelist=[429, 503], backoff_factor=5)))


def fetch_article(title: str) -> tuple[str, str]:
    """Return the final title (after redirects) and the text of an article."""
    params = {
        "action": "parse", "format": "json", "formatversion": 2,
        "prop": "text", "redirects": 1, "page": title,
    }
    response = session.get(API_URL, params=params, headers=HEADERS, timeout=60)
    response.raise_for_status()
    data = response.json()
    if "error" in data:
        raise ValueError(f"{title}: {data['error']['info']}")
    text = html_to_text(data["parse"]["text"])
    if not text:
        raise ValueError(f"Article is empty: {title}")
    return data["parse"]["title"], text


def save_article(source: dict, title: str, text: str) -> None:
    metadata = {
        "title": title,
        "period": source["period"],
        "sort_order": source["sort_order"],
        "url": "https://vi.wikipedia.org/wiki/" + quote(title.replace(" ", "_")),
        "license": "CC BY-SA",
        "downloaded_at": date.today().isoformat(),
    }
    front_matter = yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False)
    path = RAW_DATA_DIR / f"{source['slug']}.md"
    path.write_text(f"---\n{front_matter}---\n\n{text}\n", encoding="utf-8")
    print(f"{title}: {len(text):,} characters -> {path.name}")


def main() -> None:
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    sources = yaml.safe_load(SOURCES_FILE.read_text(encoding="utf-8"))["articles"]
    for source in sources:
        title, text = fetch_article(source["title"])
        save_article(source, title, text)
        time.sleep(DELAY_SECONDS)


if __name__ == "__main__":
    main()
