from urllib.parse import urlsplit
from bs4 import BeautifulSoup, Tag
from typing import TypedDict
import requests

class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]

def normalize_url(url: str):
    split = urlsplit(url)
    net_loc = split.netloc
    path = split.path.rstrip("/")
    return f"{net_loc}{path}"

def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    heading_tag = soup.find(["h1", "h2"])
    if isinstance(heading_tag, Tag):
        return heading_tag.get_text(strip=True)
    return ""

def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    main_tag = soup.find("main")
    if isinstance(main_tag, Tag):
        paragraph_tag = main_tag.find("p")
        if isinstance(paragraph_tag, Tag):
            return paragraph_tag.get_text(strip=True)
    paragraph_tag = soup.find("p")
    if isinstance(paragraph_tag, Tag):
        return paragraph_tag.get_text(strip=True)
    return ""

def get_urls_from_html(html, base_url) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    urls = []
    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"]
        if href.startswith("http://") or href.startswith("https://"):
            urls.append(href)
        elif href.startswith("/"):
            urls.append(base_url.rstrip("/") + href)
    return urls

def get_images_from_html(html, base_url) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    images = []
    for img_tag in soup.find_all("img", src=True):
        src = img_tag["src"]
        if src.startswith("http://") or src.startswith("https://"):
            images.append(src)
        elif src.startswith("/"):
            images.append(base_url.rstrip("/") + src)
    return images

def extract_page_data(html: str, base_url: str) -> PageData:
    return {
        "url": base_url,
        "heading": get_heading_from_html(html),
        "first_paragraph": get_first_paragraph_from_html(html),
        "outgoing_links": get_urls_from_html(html, base_url),
        "image_urls": get_images_from_html(html, base_url)
    }

def get_html(url: str) -> str:
    try:
        response = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})
        if response.headers.get("Content-Type", "").split(";")[0] != "text/html":
            raise ValueError(f"URL {url} did not return HTML content")
        if response.status_code >= 400:
            raise ValueError(f"URL {url} returned status code {response.status_code}")
        return response.text
    except requests.RequestException as e:
        raise ValueError(f"Error fetching {url}: {e}")
