import asyncio
import sys
from crawl import crawl_site_async

async def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    if len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit(1)
    base_url = sys.argv[1]
    print(f"starting crawl of: {base_url}")
    crawl_results: dict = await crawl_site_async(base_url, 5)
    print(len(crawl_results))
    for page in crawl_results.values():
        print(f"URL: {page['url']}")
        print(f"Heading: {page['heading']}")
        print(f"First Paragraph: {page['first_paragraph']}")
        print(f"Outgoing Links: {page['outgoing_links']}")
        print(f"Image URLs: {page['image_urls']}")
        print()
    sys.exit(0)

if __name__ == "__main__":
    asyncio.run(main())
