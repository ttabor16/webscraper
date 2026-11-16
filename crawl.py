from urllib.parse import urlsplit
from bs4 import BeautifulSoup, Tag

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
