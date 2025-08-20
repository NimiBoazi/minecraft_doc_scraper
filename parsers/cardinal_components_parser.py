"""
Cardinal Components API Documentation Parser

This module implements a specialized parser for Cardinal Components API Markdown documentation.
It converts Markdown files into structured JSON chunks suitable for data processing,
knowledge base creation, or machine learning training datasets.
"""

import os
import re
import json
from bs4 import BeautifulSoup, NavigableString
from markdown_it import MarkdownIt

# Utility Functions
# These functions handle text processing and document chunking
# In a production environment, these would ideally be in a shared utility module

def clean_text(text: str) -> str:
    """
    Normalize and clean whitespace in text content.
    
    Args:
        text: The input string to clean
        
    Returns:
        A string with normalized whitespace and trimmed edges
    """
    return ' '.join(text.split()).strip()

def create_chunks(element, base_metadata: dict) -> list:
    """
    Segment HTML content into logical chunks based on heading hierarchy.
    
    This function traverses the HTML document tree and creates content chunks
    that preserve the document's hierarchical structure. Each chunk includes
    its heading path for context preservation.
    
    Args:
        element: BeautifulSoup element containing the HTML structure
        base_metadata: Dictionary of metadata to include with each chunk
        
    Returns:
        List of dictionaries, each containing content and metadata
    """
    chunk_list = []
    current_content = []
    current_path = []
    
    content_tags = element.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'ul', 'ol', 'pre'])
    
    for tag in content_tags:
        is_heading = tag.name.startswith('h') and tag.name[1:].isdigit()
        
        if is_heading:
            if len(current_content) > 1:
                # Complete the current chunk and add it to the list
                chunk_list.append({"content": ' '.join(current_content), "metadata": {**base_metadata, "heading_path": list(current_path)}})
                
            level = int(tag.name[1:])
            heading_text = clean_text(tag.get_text())
            
            # Update the heading path based on the current heading level
            while len(current_path) >= level:
                current_path.pop()
            current_path.append(heading_text)
            
            # Start a new content section with the heading
            current_content = [heading_text + "."]
            
        elif tag.name == 'pre':
            # Format code blocks with appropriate syntax highlighting
            lang = 'java'  # Default language for Cardinal Components
            code_text = clean_text(tag.get_text())
            formatted_code_block = f"\n```{lang}\n{code_text}\n```\n"
            current_content.append(formatted_code_block)
        else:
            # Process regular content (paragraphs, lists, etc.)
            text = clean_text(tag.get_text())
            if text:
                current_content.append(text)
                
    # Add the final chunk if content exists
    if len(current_content) > 1:
        chunk_list.append({"content": ' '.join(current_content), "metadata": {**base_metadata, "heading_path": list(current_path)}})
        
    return chunk_list

# Main Parsing Function for Cardinal Components API Documentation

def parse_cardinal_components_md(file_path: str):
    """
    Parse a Cardinal Components API Markdown file into structured chunks.
    
    This function processes a single Markdown file from the Cardinal Components API
    documentation, extracts metadata, and segments content into meaningful chunks.
    
    Args:
        file_path: Path to the Markdown file to process
        
    Returns:
        List of content chunks with associated metadata
        
    Raises:
        Exception: If parsing fails, with detailed error information
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            markdown_content = f.read()

        # Convert Markdown to HTML for structured parsing
        md_converter = MarkdownIt()
        html_content = md_converter.render(markdown_content)
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Extract metadata from the document
        title = os.path.splitext(os.path.basename(file_path))[0]  # Default to filename
        h1 = soup.find('h1')
        if h1:
            title = clean_text(h1.get_text())

        # Extract module reference from markdown content
        module_ref = "unknown"
        match = re.search(r'module ref: \*\*(.*?)\*\*', markdown_content, re.IGNORECASE)
        if match:
            module_ref = match.group(1)

        # Construct base metadata for all chunks from this document
        base_metadata = {
            "source_file": file_path,
            "title": title,
            "description": "",  # Not available in this documentation format
            "framework": "Cardinal Components",
            "module": module_ref,
            "version": "unknown"  # Version info not consistently available
        }

        # Process document content into structured chunks
        chunks = create_chunks(soup, base_metadata)
        
        if chunks:
            return chunks
        else:
            return []
            
    except Exception as e:
        print(f"  -> FAILED to process file {file_path}. Reason: {e}")
        raise