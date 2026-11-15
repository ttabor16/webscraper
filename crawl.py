from urllib.parse import urlsplit

def normalize_url(url: str):
    split = urlsplit(url)
    net_loc = split.netloc
    path = split.path.rstrip("/")
    return f"{net_loc}{path}"