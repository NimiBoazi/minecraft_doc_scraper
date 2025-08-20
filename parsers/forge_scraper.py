"""
Forge Documentation Parser Module

This module provides functions for parsing Minecraft Forge HTML documentation into
structured JSON chunks. It focuses on extracting content while preserving
hierarchical heading structures and code blocks.

The parser is designed to work with the Forge documentation structure and
converts HTML into clean, readable text chunks with appropriate metadata.
"""

import re
from bs4 import BeautifulSoup, NavigableString

def clean_text(text: str) -> str:
    """
    Normalizes whitespace in text content.
    
    Args:
        text (str): The raw text to clean
        
    Returns:
        str: Text with normalized whitespace (no extra spaces, tabs, or newlines)
    """
    return ' '.join(text.split()).strip()

def create_chunks(element, base_metadata: dict) -> list:
    """
    Creates structured content chunks based on heading hierarchy in HTML.
    
    This function traverses an HTML element tree and organizes content into
    chunks based on heading tags (h1-h6). It preserves the heading hierarchy
    and specially formats code blocks for markdown compatibility.
    
    Args:
        element: BeautifulSoup element containing the HTML to process
        base_metadata (dict): Base metadata to include with each chunk
        
    Returns:
        list: List of dictionaries, each containing a content chunk and its metadata
              with heading path for hierarchical context
    """
    chunk_list = []
    current_content = []
    current_path = []

    for child in element.children:
        if isinstance(child, NavigableString):
            continue

        if child.name and child.name.startswith('h'):
            if current_content:
                chunk_list.append({
                    "content": ' '.join(current_content),
                    "metadata": {**base_metadata, "heading_path": list(current_path)}
                })
            
            level = int(child.name[1])
            heading_text = clean_text(child.get_text())
            
            while len(current_path) >= level:
                current_path.pop()
            current_path.append(heading_text)
            
            current_content = [heading_text + "."]
        else:
            if child.name == 'pre' and hasattr(child, 'attrs'):
                lang_class = child.find('code', class_=True)
                lang = ''
                if lang_class and lang_class.get('class'):
                    lang_candidates = [c.replace('language-', '') for c in lang_class['class'] if c.startswith('language-')]
                    if lang_candidates:
                        lang = lang_candidates[0]
                code_text = child.get_text()
                current_content.append(f"\n```{lang}\n{code_text.strip()}\n```\n")
            else:
                text = clean_text(child.get_text())
                if text:
                    current_content.append(text)

    if current_content:
        chunk_list.append({
            "content": ' '.join(current_content),
            "metadata": {**base_metadata, "heading_path": list(current_path)}
        })
    return chunk_list

def parse_html_to_chunks(html_content: str, base_metadata: dict) -> list:
    """
    Main parsing function that converts HTML content to structured chunks.
    
    This function identifies the main article content from Forge documentation HTML,
    and processes it into a list of content chunks with appropriate metadata.
    
    Args:
        html_content (str): Raw HTML content from a Forge documentation page
        base_metadata (dict): Base metadata to include with each chunk (e.g., source URL)
        
    Returns:
        list: List of chunk dictionaries, each containing content and metadata
        
    Note:
        Returns an empty list if no article tag is found in the HTML
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    article = soup.find('article', class_='docs-entry')
    if not article:
        print(f"  Warning: No <article> tag found for {base_metadata.get('source_url', 'unknown URL')}.")
        return []

    return create_chunks(article, base_metadata)

def get_filename_from_url(url: str) -> str:
    """
    Generates a safe filename from a URL.
    
    Args:
        url (str): The URL to convert to a filename
        
    Returns:
        str: A sanitized filename based on the URL path, with .json extension
    """
    from urllib.parse import urlparse
    path = urlparse(url).path
    filename = path.strip('/').replace('/', '_')
    filename = re.sub(r'[^a-zA-Z0-9_]', '', filename)
    return f"{filename}.json" if filename else "parsed_page.json"