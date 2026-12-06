import sys
from crawl import get_html, crawl_page

def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit([1])
    if len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit([1])
    base_url = sys.argv[1]
    print(f"starting crawl of: {base_url}")
    crawl_results: dict = crawl_page(base_url)
    print(len(crawl_results))
    for key,value in crawl_results.items():
        print(f"URL: {key}")
        print(f"Heading: {value['heading']}")
        print(f"First Paragraph: {value['first_paragraph']}")
        print(f"Outgoing Links: {value['outgoing_links']}")
        print(f"Image URLs: {value['image_urls']}")
        print()
    sys.exit([0])

if __name__ == "__main__":
    main()
