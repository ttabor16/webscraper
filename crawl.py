import asyncio
import aiohttp
from urllib.parse import urlsplit, urljoin
from bs4 import BeautifulSoup, Tag
from typing import TypedDict
import requests

class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]

class AsyncCrawler():
    def __init__(self, base_url: str, max_concurrency: int):
        self.base_url = base_url
        self.base_domain = urlsplit(base_url).netloc
        self.page_data = {}
        self.visited = set()
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.session = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url: str):
        async with self.lock:
            if normalized_url in self.visited:
                return False
            self.visited.add(normalized_url)
            return True

    async def get_html(self, url: str) -> str:
        try:
            async with self.session.get(url, headers={"User-Agent": "BootCrawler/1.0"}) as response:
                if response.headers.get("Content-Type", "").split(";")[0] != "text/html":
                    raise ValueError(f"URL {url} did not return HTML content")
                if response.status >= 400:
                    raise ValueError(f"URL {url} returned status code {response.status}")
                return await response.text()
        except aiohttp.ClientError as e:
            raise ValueError(f"Error fetching {url}: {e}")

    async def crawl_page(self, current_url: str) -> None:
        current_url_domain = urlsplit(current_url).netloc
        if current_url_domain != self.base_domain:
            return
        current_url_normalized = normalize_url(current_url)
        if not await self.add_page_visit(current_url_normalized):
            return
        async with self.semaphore:
            try:
                current_html = await self.get_html(current_url)
                print(f"Crawling URL: {current_url}")
                page_info = extract_page_data(current_html, current_url)
                async with self.lock:
                    self.page_data[current_url_normalized] = page_info
            except ValueError as e:
                print(e)
                return
        tasks = []
        for link in page_info["outgoing_links"]:
            tasks.append(asyncio.create_task(self.crawl_page(link)))
        await asyncio.gather(*tasks)

    async def crawl(self)-> dict:
        await self.crawl_page(self.base_url)
        return self.page_data

async def crawl_site_async(url:str, max_concurrent: int = 1) -> dict:
    async with AsyncCrawler(url, max_concurrent) as crawler:
        return await crawler.crawl()
    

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
        urls.append(urljoin(base_url, href))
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

def crawl_page(base_url: str, current_url=None, page_data=None)-> dict:
    base_url_domain = urlsplit(base_url).netloc
    if current_url is None:
            current_url = base_url
    if page_data is None:
        page_data = {}
    current_url_domain = urlsplit(current_url).netloc
    if current_url_domain != base_url_domain:
        return
    current_url_normalized = normalize_url(current_url)
    if current_url_normalized in page_data:
        return
    current_html = get_html(current_url)
    print(f"Crawling URL: {current_url}")
    page_data[current_url_normalized] = extract_page_data(current_html, current_url)
    if "outgoing_links" in page_data[current_url_normalized]:
        for link in page_data[current_url_normalized]["outgoing_links"]:
            crawl_page(base_url, link, page_data)
    return page_data
