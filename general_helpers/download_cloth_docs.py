"""
Cloth Config Documentation Downloader

This script automates the retrieval of Markdown documentation from the Cloth Config GitBook.
It parses the site's XML sitemap to discover all documentation pages, then attempts to 
download the raw Markdown source for each page by appending '.md' to the page URLs.

The script includes error handling for common issues, respects rate limits, and
maintains a clean organization of the downloaded files.
"""

import os
import re
import time
import requests
import xml.etree.ElementTree as ET

# Configuration Constants
SITEMAP_URL = "https://shedaniel.gitbook.io/cloth-config/sitemap-pages.xml"  # XML sitemap location
OUTPUT_DIR = "cloth_config_docs"  # Local directory to store downloaded files
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"  # XML namespace for sitemap parsing

def fetch_content(url: str) -> str:
    """
    Retrieves text content from a specified URL with error handling.
    
    GitBook-specific behavior: Some pages don't expose their Markdown source,
    resulting in 404 errors which are handled gracefully.
    
    Args:
        url: The URL to fetch content from
        
    Returns:
        The text content of the URL if successful, None if file not found
        
    Raises:
        Various request exceptions for network or server errors
    """
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as e:
        # GitBook returns a 404 for pages that don't have a direct .md source,
        # so we'll handle that gracefully.
        if e.response and e.response.status_code == 404:
            print(f"  -> INFO: No direct .md source found for this page (404 Not Found). Skipping.")
            return None
        print(f"  -> ERROR: Could not fetch URL {url}. Reason: {e}")
        raise

def get_filename_from_url(url: str) -> str:
    """
    Converts a URL into a safe, descriptive filename.
    
    Extracts the last segment of the URL path (typically the most descriptive part)
    and converts it to a filename-safe string by removing invalid characters.
    
    Args:
        url: The URL to convert to a filename
        
    Returns:
        A sanitized filename with .md extension
    """
    # Extract the last segment of the URL path
    slug = url.rstrip('/').split('/')[-1]
    # Remove any characters that aren't safe for filenames
    filename = re.sub(r'[^a-zA-Z0-9_-]', '', slug)
    return f"{filename}.md"

def main():
    """
    Orchestrates the entire documentation download process.
    
    Workflow:
    1. Creates the output directory
    2. Fetches and parses the sitemap XML
    3. Extracts all page URLs
    4. Iteratively downloads each page's Markdown source
    5. Saves content to appropriately named files
    6. Reports on the overall success rate
    """
    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Output will be saved to the '{OUTPUT_DIR}' directory.")

    try:
        # Fetch and validate the sitemap
        print(f"\nFetching sitemap from: {SITEMAP_URL}")
        sitemap_content = fetch_content(SITEMAP_URL)
        if not sitemap_content:
            print("Could not fetch the sitemap. Aborting.")
            return

        # Parse XML and extract page URLs using the sitemap namespace
        root = ET.fromstring(sitemap_content)
        page_urls = [
            loc.text for loc in root.findall(f'.//{SITEMAP_NS}url/{SITEMAP_NS}loc')
        ]
        
        if not page_urls:
            print("Could not find any URLs in the sitemap. Aborting.")
            return

        total_pages = len(page_urls)
        print(f"Found {total_pages} pages in the sitemap. Starting download process...\n")

        downloaded_count = 0
        for i, page_url in enumerate(page_urls):
            # Append .md to the page URL to request the Markdown source
            markdown_url = page_url + ".md"
            print(f"[{i + 1}/{total_pages}] Attempting to download: {markdown_url}")

            try:
                # Retrieve the Markdown content if available
                markdown_content = fetch_content(markdown_url)

                # Skip files that returned None (typically 404 errors)
                if markdown_content is None:
                    continue

                # Generate a safe filename and save the content
                filename = get_filename_from_url(page_url)
                output_filepath = os.path.join(OUTPUT_DIR, filename)

                with open(output_filepath, 'w', encoding='utf-8') as f:
                    f.write(markdown_content)
                
                downloaded_count += 1
                print(f"  -> SUCCESS: Saved to '{output_filepath}'")

                # Introduce a delay to avoid overwhelming the server
                time.sleep(0.5)

            except Exception as e:
                print(f"  -> FAILED to process URL {page_url}. Reason: {e}")

        # Report final statistics
        print(f"\n--- Download complete. Successfully downloaded {downloaded_count} of {total_pages} pages. ---")

    except Exception as e:
        print(f"A critical error occurred: {e}")


if __name__ == '__main__':
    main()