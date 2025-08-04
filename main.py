import requests
from bs4 import BeautifulSoup
from collections import defaultdict
from urllib.parse import urljoin, urlparse
import unittest
from unittest.mock import patch, MagicMock
import sys
from io import StringIO

class WebCrawler:
    def __init__(self):
        self.index = defaultdict(str)
        self.visited = set()

    def crawl(self, url, base_url=None):
        if url in self.visited:
            return
        self.visited.add(url)

        try:
            response = requests.get(url, timeout=5)
            soup = BeautifulSoup(response.text, 'html.parser')
            self.index[url] = soup.get_text()

            for link in soup.find_all('a'):
                href = link.get('href')
                if href:
                    absolute_url = urljoin(base_url or url, href)
                    if absolute_url.startswith(base_url or url):
                        self.crawl(absolute_url, base_url or url)
        except Exception as e:
            print(f"Error crawling {url}: {e}")

    def search(self, keyword):
        results = []
        for url, text in self.index.items():
            if keyword.lower() in text.lower():
                results.append(url)
        return results

    def print_results(self, results):
        if results:
            print("Search results:")
            for result in results:
                print(f"- {result}")
        else:
            print("No results found.")


# ============== UNIT TESTS ==============

class WebCrawlerTests(unittest.TestCase):
    @patch('requests.get')
    def test_crawl_success(self, mock_get):
        sample_html = """
        <html><body>
            <h1>Welcome!</h1>
            <a href="/about">About Us</a>
            <a href="https://external.com">External</a>
        </body></html>
        """
        mock_response = MagicMock()
        mock_response.text = sample_html
        mock_get.return_value = mock_response

        crawler = WebCrawler()
        crawler.crawl("https://example.com")

        self.assertIn("https://example.com", crawler.index)
        self.assertIn("https://example.com/about", crawler.visited)
        self.assertNotIn("https://external.com", crawler.visited)  # Should not follow external link

    @patch('requests.get')
    def test_crawl_error(self, mock_get):
        mock_get.side_effect = requests.exceptions.RequestException("Test Error")

        crawler = WebCrawler()
        crawler.crawl("https://example.com")

        self.assertIn("https://example.com", crawler.visited)
        self.assertNotIn("https://example.com", crawler.index)

    def test_search_logic(self):
        crawler = WebCrawler()
        crawler.index["page1"] = "This has the keyword here."
        crawler.index["page2"] = "Another unrelated page."
        results = crawler.search("keyword")
        self.assertEqual(results, ["page1"])

    def test_search_case_insensitive(self):
        crawler = WebCrawler()
        crawler.index["page1"] = "KEYWORD in capital letters."
        results = crawler.search("keyword")
        self.assertEqual(results, ["page1"])

    def test_search_not_found(self):
        crawler = WebCrawler()
        crawler.index["page1"] = "Some random text."
        results = crawler.search("nonexistent")
        self.assertEqual(results, [])

    def test_print_results_found(self):
        crawler = WebCrawler()
        captured_output = StringIO()
        sys.stdout = captured_output

        crawler.print_results(["https://test.com/page"])
        sys.stdout = sys.__stdout__

        self.assertIn("Search results:", captured_output.getvalue())
        self.assertIn("- https://test.com/page", captured_output.getvalue())

    def test_print_results_empty(self):
        crawler = WebCrawler()
        captured_output = StringIO()
        sys.stdout = captured_output

        crawler.print_results([])
        sys.stdout = sys.__stdout__

        self.assertIn("No results found.", captured_output.getvalue())


# ============== MAIN LOGIC ==============

def main():
    crawler = WebCrawler()
    start_url = "https://example.com"
    print(f"Crawling from {start_url} ...")
    crawler.crawl(start_url)

    keyword = "example"
    print(f"\nSearching for keyword: '{keyword}'")
    results = crawler.search(keyword)
    crawler.print_results(results)


if __name__ == "__main__":
    # Run tests before main execution
    print("\nRunning unit tests...\n")
    unittest.main(argv=[''], exit=False, verbosity=2)

    # Then run the main web crawler
    print("\nRunning main web crawler...\n")
    main()
