import asyncio
import sys
from crawl import crawl_site_async
from json_report import write_json_report

async def main():
    expected_command = "uv run main.py <base_url> <max_concurrent> <max_pages>"
    if len(sys.argv) < 4:
        print("not enough arguments provided")
        print(f"Expected command: {expected_command}")
        sys.exit(1)
    if len(sys.argv) > 4:
        print("too many arguments provided")
        print(f"Expected command: {expected_command}")
        sys.exit(1)
    try:
        base_url = sys.argv[1]
        max_concurrent = int(sys.argv[2])
        max_pages = int(sys.argv[3])
        if max_concurrent <= 0 or max_pages <= 0:
            raise ValueError("max_concurrent and max_pages must be positive integers")
    except ValueError as e:
        print(f"Error parsing arguments: {e}")
        print(f"Expected command: {expected_command}")
        sys.exit(1)
    print(f"starting crawl of: {base_url}")
    try:
        crawl_results: dict = await crawl_site_async(base_url, max_concurrent, max_pages)
    except Exception as e:
        print(f"Error during crawl: {e}")
        sys.exit(1)
    """  print(len(crawl_results))
    for page in crawl_results.values():
        print(f"URL: {page['url']}")
        print(f"Heading: {page['heading']}")
        print(f"First Paragraph: {page['first_paragraph']}")
        print(f"Outgoing Links: {page['outgoing_links']}")
        print(f"Image URLs: {page['image_urls']}")
        print() """
    write_json_report(crawl_results)
    sys.exit(0)

if __name__ == "__main__":
    asyncio.run(main())
