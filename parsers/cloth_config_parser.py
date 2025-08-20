"""
Cloth Config Documentation Parser

This module implements a specialized parser for Cloth Config Markdown documentation.
It handles YAML frontmatter, special code blocks, and hierarchical headings,
transforming them into structured JSON chunks suitable for further processing.
"""

import os
import re
import json
import yaml
from bs4 import BeautifulSoup, NavigableString
from markdown_it import MarkdownIt

# Utility Functions for Text Processing and Document Chunking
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
    
    This function accurately maintains the document's hierarchical structure
    by tracking heading levels and parent-child relationships. It creates
    content chunks with appropriate metadata and heading paths.
    
    Args:
        element: BeautifulSoup element containing the HTML structure
        base_metadata: Dictionary of metadata to include with each chunk
        
    Returns:
        List of dictionaries, each containing content and metadata
    """
    chunk_list = []
    current_content = []
    # The path will now store tuples of (level, text) to track hierarchy
    current_path = []
    
    # Use find_all to get a flat list of all relevant tags in order
    content_tags = element.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'ul', 'ol', 'pre'])

    for tag in content_tags:
        is_heading = tag.name.startswith('h') and tag.name[1:].isdigit()
        
        if is_heading:
            # Create a chunk from accumulated content before starting a new heading section
            if len(current_content) > 1:
                # Get just the text part of the path for the metadata
                path_texts = [text for level, text in current_path]
                chunk_list.append({
                    "content": ' '.join(current_content),
                    "metadata": {**base_metadata, "heading_path": path_texts}
                })
            
            # Update the heading path based on current heading level
            level = int(tag.name[1:])
            heading_text = clean_text(tag.get_text())
            
            # Pop headings from the path that are at the same or a deeper level
            # This is the key to correctly handling sibling headings.
            while current_path and current_path[-1][0] >= level:
                current_path.pop()

            # Now, append the new heading to the corrected path
            current_path.append((level, heading_text))
            
            # Start the new chunk's content with its heading
            current_content = [heading_text + "."]

        # Process different content types appropriately
        else:
            if tag.name == 'pre':
                # Handle code blocks with language detection
                lang = ''
                code_tag = tag.find('code')
                if code_tag and code_tag.get('class'):
                    lang_candidates = [c.replace('language-', '') for c in code_tag['class'] if c.startswith('language-')]
                    if lang_candidates: lang = lang_candidates[0]
                code_text = clean_text(tag.get_text())
                formatted_code_block = f"\n```{lang}\n{code_text}\n```\n"
                current_content.append(formatted_code_block)
            else:
                # Process regular content (paragraphs, lists, etc.)
                text = clean_text(tag.get_text())
                if text:
                    current_content.append(text)

    # Finalize by adding the last chunk if it has content
    if len(current_content) > 1:
        path_texts = [text for level, text in current_path]
        chunk_list.append({
            "content": ' '.join(current_content),
            "metadata": {**base_metadata, "heading_path": path_texts}
        })
        
    return chunk_list


# YAML and Markdown Processing Functions

def parse_yaml_frontmatter(markdown_content: str) -> (dict, str):
    """
    Extract YAML frontmatter from a Markdown document.
    
    Many documentation files include metadata as YAML frontmatter
    enclosed between --- markers at the start of the file.
    
    Args:
        markdown_content: Raw Markdown content that may contain frontmatter
        
    Returns:
        A tuple containing (extracted_metadata_dict, remaining_content)
    """
    frontmatter = {}
    content = markdown_content
    pattern = re.compile(r'^\s*---\s*\n(.*?\n)---\s*\n', re.DOTALL)
    match = pattern.match(markdown_content)
    if match:
        yaml_content = match.group(1)
        try:
            frontmatter = yaml.safe_load(yaml_content)
            content = markdown_content[match.end():]
        except yaml.YAMLError: pass
    return frontmatter, content

def preprocess_cloth_markdown(markdown_content: str) -> str:
    """
    Preprocess Cloth Config's specialized Markdown syntax.
    
    The Cloth Config documentation uses custom syntax for code blocks 
    and hint sections that needs to be converted to standard Markdown.
    
    Args:
        markdown_content: Raw Markdown content with custom syntax
        
    Returns:
        Preprocessed Markdown with standard syntax
    """
    def code_replacer(match):
        title_part = match.group(1)
        code_content = match.group(2)
        lang = ''
        if 'title' in title_part:
            if 'build.gradle' in title_part: lang = 'groovy'
            elif 'java' in title_part.lower(): lang = 'java'
        return f'```{lang}\n{code_content.strip()}\n```'
    content = re.sub(r'{% code(.*?)%}\s*```(.*?)```\s*{% endcode %}', code_replacer, markdown_content, flags=re.DOTALL)
    content = re.sub(r'{% hint.*?%}(.*?){% endhint %}', r'> \1', content, flags=re.DOTALL)
    return content

def parse_cloth_config_md(file_path: str):
    """
    Parse a Cloth Config Markdown file into structured chunks.
    
    This function processes a Markdown file from the Cloth Config documentation,
    extracting frontmatter metadata, preprocessing custom syntax, and 
    segmenting content into logical chunks with appropriate metadata.
    
    Args:
        file_path: Path to the Markdown file to process
        
    Returns:
        List of content chunks with associated metadata
        
    Raises:
        Exception: If parsing fails, with detailed error information
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            original_markdown = f.read()
            
        # Extract YAML frontmatter and preprocess custom Markdown syntax
        frontmatter, content_without_frontmatter = parse_yaml_frontmatter(original_markdown)
        processed_markdown = preprocess_cloth_markdown(content_without_frontmatter)
        
        # Convert processed Markdown to HTML for structured parsing
        md_converter = MarkdownIt()
        html_content = md_converter.render(processed_markdown)
        soup = BeautifulSoup(html_content, 'html.parser')
        # Extract document title from heading or frontmatter
        title = "Untitled"
        h1 = soup.find('h1')
        if h1:
            title = clean_text(h1.get_text())
        elif 'title' in frontmatter:
            title = frontmatter['title']
            
        # Construct base metadata for all chunks from this document
        base_metadata = {
            "source_file": file_path, "title": title,
            "description": frontmatter.get('description', ''),
            "framework": "Cloth Config", "version": "unknown"
        }
        
        # Process document into chunks
        chunks = create_chunks(soup, base_metadata)
        
        # Return results or empty list if no chunks were generated
        if chunks:
            return chunks
        else:
            return []
    except Exception as e:
        print(f"  -> FAILED to process file {file_path}. Reason: {e}")
        raise




