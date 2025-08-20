"""
Fabric Documentation Parser

This module implements a specialized parser for Fabric documentation Markdown files.
It handles YAML frontmatter, code snippet injection, and document structure analysis,
transforming documentation into structured chunks suitable for knowledge bases or ML datasets.

Key features:
- Intelligent code snippet injection from referenced source files
- YAML frontmatter parsing for metadata extraction
- Hierarchical document structure preservation
- Robust error handling with informative fallbacks
"""

import os
import re
import yaml
from bs4 import BeautifulSoup, NavigableString
from markdown_it import MarkdownIt

# Text Processing and Document Structure Utilities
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
    for child in element.children:
        if isinstance(child, NavigableString): continue
        is_heading = child.name and child.name.startswith('h') and child.name[1:].isdigit()
        if is_heading:
            if current_content:
                chunk_list.append({
                    "content": ' '.join(current_content),
                    "metadata": {**base_metadata, "heading_path": list(current_path)}
                })
            level = int(child.name[1:])
            heading_text = clean_text(child.get_text())
            while len(current_path) >= level: current_path.pop()
            current_path.append(heading_text)
            current_content = [heading_text + "."]
        elif child.name == 'pre':
            # Handle code blocks with language detection
            code_tag = child.find('code')
            lang = ''
            if code_tag and code_tag.get('class'):
                lang_candidates = [c.replace('language-', '') for c in code_tag['class'] if c.startswith('language-')]
                if lang_candidates:
                    lang = lang_candidates[0] # Get the string, not the list
            code_text = child.get_text().strip()
            formatted_code_block = f"\n```{lang}\n{code_text}\n```\n"
            current_content.append(formatted_code_block)
        else:
            # Process regular content (paragraphs, lists, etc.)
            text = clean_text(child.get_text())
            if text: current_content.append(text)
    # Add the final chunk if content exists
    if current_content:
        chunk_list.append({
            "content": ' '.join(current_content),
            "metadata": {**base_metadata, "heading_path": list(current_path)}
        })
    return chunk_list


# Metadata and Frontmatter Processing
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
        except yaml.YAMLError as e:
            print(f"  Warning: Could not parse YAML frontmatter. Error: {e}")
    return frontmatter, content


# Code Snippet Injection System
def inject_code_into_markdown(markdown_content: str, base_dir: str) -> str:
    """
    Intelligently inject code snippets from referenced source files into Markdown.
    
    Parses special directives in the format @[code lang=... transcludeWith:::marker](@/path/to/file)
    and replaces them with either the actual code snippet or a helpful fallback message.
    
    Args:
        markdown_content: The Markdown content containing code injection directives
        base_dir: The base directory for resolving relative file paths
        
    Returns:
        Processed Markdown with injected code snippets or fallback messages
    """
    # Regular expression pattern to identify code injection directives
    directive_pattern = re.compile(
        r'@\['                               # @[ 
        r'code[^\]]*?\blang=([^\s\]]+)'      # lang
        r'[^\]]*?\btranscludeWith=:::'       # until transcludeWith
        r'([^\s\]]+)'                        # marker
        r'[^\]]*]\(@/([^)]+)\)',             # path
        re.IGNORECASE
    )

    def replacer(match):
        # Extract language, marker, and file path from the directive
        lang, marker, relative_path = match.groups()
        full_path = os.path.join(base_dir, relative_path)

        try:
            # Read the referenced source file
            with open(full_path, "r", encoding="utf-8") as f:
                code_content = f.read().replace("\r\n", "\n")

            # Search for the marker that identifies the target code snippet
            snippet_pattern = re.compile(
                rf'^[ \t]*//[ \t]*:::[ \t]*{re.escape(marker)}[^\n]*\n(.*?)^[ \t]*//[ \t]*:::[^\n]*$',
                re.DOTALL | re.MULTILINE
            )

            m = snippet_pattern.search(code_content)
            if m:
                # Found the marker and extracted the snippet
                snippet = m.group(1).rstrip()
                return f"\n```{lang}\n{snippet}\n```\n"

            # File exists but marker not found - provide helpful guidance
            return (
                "\n```\n"
                f"// A code snippet marked with ':::{marker}' was expected here.\n"
                f"// The full source file is {relative_path}\n"
                "```\n"
            )

        except FileNotFoundError:
            # File doesn't exist - provide clear error message
            return (
                "\n```\n"
                f"// The code file {relative_path} could not be found.\n"
                "```\n"
            )

    # Replace all directive matches with either code snippets or helpful messages
    return directive_pattern.sub(replacer, markdown_content)


# Main Documentation Processing Function
def parse_markdown_file(markdown_file_path: str, repo_root_dir: str, framework: str):
    """
    Process a Markdown documentation file into structured content chunks.
    
    This comprehensive function handles the complete parsing workflow:
    1. Reads the source Markdown file
    2. Extracts YAML frontmatter for metadata
    3. Injects referenced code snippets
    4. Converts to HTML for structured parsing
    5. Segments content into logical chunks with appropriate metadata
    
    Args:
        markdown_file_path: Path to the Markdown file to process
        repo_root_dir: Base directory for resolving relative paths
        framework: Framework identifier for metadata
        
    Returns:
        List of content chunks with associated metadata
        
    Raises:
        Various exceptions including file access errors or parsing failures
    """
    try:
        # Read the source Markdown file
        with open(markdown_file_path, 'r', encoding='utf-8') as f:
            original_markdown = f.read()
            
        # Extract metadata from frontmatter
        frontmatter, content_without_frontmatter = parse_yaml_frontmatter(original_markdown)
        
        # Process code injection directives
        hybrid_markdown = inject_code_into_markdown(content_without_frontmatter, repo_root_dir)
        
        # Convert processed Markdown to HTML for structured parsing
        md_converter = MarkdownIt()
        html_content = md_converter.render(hybrid_markdown)
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Extract title from frontmatter or first heading
        title = frontmatter.get('title', "Untitled")
        if title == "Untitled" and soup.find('h1'):
            title = clean_text(soup.find('h1').get_text())

        # Construct comprehensive metadata for all chunks
        base_metadata = {
            "source_file": os.path.relpath(markdown_file_path, repo_root_dir).replace(os.path.sep, '/'),
            "title": title,
            "description": frontmatter.get('description', ''),
            "framework": framework,
            "version": "unknown"
        }

        # Process document into chunks with hierarchical structure
        chunks = create_chunks(soup, base_metadata)
        return chunks if chunks else []
            
    except Exception as e:
        # Re-raise exceptions for proper error handling upstream
        raise e