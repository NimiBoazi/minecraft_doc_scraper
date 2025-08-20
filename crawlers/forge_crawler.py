"""
Minecraft Forge Documentation Crawler

This script crawls the Minecraft Forge documentation website, extracts content from
HTML pages, and saves the processed content as structured JSON files. It includes:

1. Sitemap discovery and parsing for comprehensive coverage
2. Filtering for English language documentation only
3. HTML content extraction and metadata collection
4. Integration with the forge_scraper module for HTML parsing
5. Saving processed content to JSON files for downstream analysis

The crawler respects rate limits to avoid overloading the target server.
"""

import time
import requests
import xml.etree.ElementTree as ET
import json
from bs4 import BeautifulSoup
import os

# Import the parser functions from our dedicated parser module
from forge_scraper import parse_html_to_chunks, get_filename_from_url, clean_text

# --- Configuration ---
# URL of the sitemap index containing links to all documentation sitemaps
SITEMAP_INDEX_URL = "https://docs.minecraftforge.net/sitemap.xml"
# XML namespace for the sitemap protocol
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
# Directory where processed content will be saved
OUTPUT_DIR = "forge_content"

def fetch_content(url: str) -> str:
    """
    Fetches text content from a given URL with proper headers.
    
    Args:
        url (str): The URL to fetch content from
        
    Returns:
        str: The text content of the HTTP response
        
    Raises:
        requests.exceptions.RequestException: If the request fails for any reason
    """
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as e:
        print(f"  ERROR: Could not fetch URL {url}. Reason: {e}")
        raise

def scrape_page_metadata(soup: BeautifulSoup, url: str) -> dict:
    """
    Extracts metadata from a Forge documentation page.
    
    This function identifies key metadata elements in the page HTML,
    including title, framework name, and version information.
    
    Args:
        soup (BeautifulSoup): Parsed HTML content
        url (str): Source URL of the page
        
    Returns:
        dict: Metadata dictionary containing source_url, title, framework, and version
    """
    # Initialize with default values
    metadata = {
        "source_url": url,
        "title": "Untitled",
        "framework": "Unknown",
        "version": "Unknown"
    }
    if soup.title and soup.title.string:
        metadata["title"] = clean_text(soup.title.string)
    try:
        labels = soup.find_all('label')
        for label in labels:
            label_text = clean_text(label.get_text())
            select_tag = label.find_next_sibling('select')
            if not select_tag: continue
            selected_option = select_tag.find('option', selected=True)
            if not selected_option: continue

            if "Docs:" in label_text:
                metadata["framework"] = clean_text(selected_option.get_text())
            elif "Version:" in label_text:
                metadata["version"] = clean_text(selected_option.get_text())
    except Exception:
        pass
    return metadata

def crawl_and_process_site(root_sitemap_url: str):
    """
    Main crawler function that orchestrates the entire crawling and processing pipeline.
    
    This function:
    1. Starts with a root sitemap index URL
    2. Identifies all version-specific sitemaps
    3. Filters for English language content only
    4. Discovers all documentation pages from each version sitemap
    5. Processes each page to extract content and metadata
    6. Saves the processed content as JSON files
    
    Args:
        root_sitemap_url (str): URL of the sitemap index containing links to version-specific sitemaps
    """
    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Ensuring output directory '{OUTPUT_DIR}' exists...")

    print(f"Starting crawl with root sitemap index: {root_sitemap_url}\n")
    
    try:
        # Step 1: Fetch and parse the sitemap index
        sitemap_index_content = fetch_content(root_sitemap_url)
        root = ET.fromstring(sitemap_index_content)
        
        # Extract URLs for version-specific documentation bases
        version_base_urls = [
            loc.text for loc in root.findall(f'.//{SITEMAP_NS}url/{SITEMAP_NS}loc')
        ]
        
        # Filter for English versions only
        english_version_urls = [url for url in version_base_urls if '/en/' in url]
        
        # Construct URLs for version-specific sitemaps
        version_sitemap_urls = [url + 'sitemap.xml' for url in english_version_urls]
        
    except Exception as e:
        print(f"FATAL: Could not parse the root sitemap index. Error: {e}")
        return

    if not version_sitemap_urls:
        print("Could not find any English version URLs in the root sitemap. Aborting.")
        return

    # Step 2: Discover all page URLs from version-specific sitemaps
    all_page_urls = set()
    print("\n--- Discovering all page URLs from English version sitemaps ---")
    for sitemap_url in version_sitemap_urls:
        print(f"  Fetching sitemap: {sitemap_url}")
        try:
            sitemap_content = fetch_content(sitemap_url)
            sitemap_root = ET.fromstring(sitemap_content)
            pages = [
                url.text for url in sitemap_root.findall(f'.//{SITEMAP_NS}url/{SITEMAP_NS}loc')
            ]
            
            # Filter the pages from this sitemap for English just in case
            english_pages = [page for page in pages if '/en/' in page]
            
            print(f"  Found {len(english_pages)} English pages.")
            for page in english_pages:
                all_page_urls.add(page)
        except Exception as e:
            print(f"  Warning: Could not process sitemap {sitemap_url}. It might not exist. Error: {e}")
    
    total_pages = len(all_page_urls)
    if total_pages == 0:
        print("\n--- No English page URLs were discovered. ---")
        return

    print(f"\n--- Discovered a total of {total_pages} unique English pages to process. Starting scraping. ---\n")

    # Step 3: Process each page
    for i, page_url in enumerate(sorted(list(all_page_urls))):
        print(f"Processing page {i + 1} of {total_pages}: {page_url}")
        try:
            # Fetch and parse the page
            html = fetch_content(page_url)
            soup = BeautifulSoup(html, 'html.parser')
            
            # Extract metadata from the page
            base_metadata = scrape_page_metadata(soup, page_url)
            
            # Process the content into chunks
            chunks = parse_html_to_chunks(html, base_metadata)
            
            # Save the chunks if any were generated
            if chunks:
                filename = get_filename_from_url(page_url)
                output_filepath = os.path.join(OUTPUT_DIR, filename)
                with open(output_filepath, 'w', encoding='utf-8') as f:
                    json.dump(chunks, f, indent=4, ensure_ascii=False)
                print(f"  -> Successfully parsed into {len(chunks)} chunks. Saved to '{output_filepath}'\n")
            else:
                print(f"  -> No content chunks were generated for this page.\n")

            # Be polite and avoid overloading the server
            time.sleep(0.5)

        except Exception as e:
            print(f"  -> FAILED to process page {page_url}. Reason: {e}\n")

    print(f"--- Crawl and processing complete. ---")


if __name__ == '__main__':
    crawl_and_process_site(SITEMAP_INDEX_URL)