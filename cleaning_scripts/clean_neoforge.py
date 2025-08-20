"""
NeoForge Documentation Cleaner

This script processes JSON files containing NeoForge documentation chunks,
implementing content-focused cleaning without structural merging.

Unlike other cleaners in this project, this script does not merge header objects
with content but focuses exclusively on text normalization while carefully
preserving code block integrity. It's designed to handle NeoForge-specific
elements like admonition blocks (:::note, :::danger, etc.) while maintaining
the original document structure.
"""

import json
import os
import re

def clean_and_standardize_content(content):
    """
    Cleans text by standardizing code fences, handling markdown links,
    and processing admonition blocks, while preserving code integrity.
    
    This function applies several targeted cleaning operations:
    1. Preserves code blocks using regex pattern splitting
    2. Processes admonition blocks (:::note, :::danger, etc.) by extracting their content
    3. Extracts text from markdown links while removing the URLs
    4. Normalizes whitespace in non-code text
    5. Standardizes code fence syntax for consistency
    
    Args:
        content (str): The raw string content to be cleaned.

    Returns:
        str: The cleaned and standardized content with code blocks preserved.
    """
    # Isolate code blocks first to protect them from other cleaning rules
    code_block_pattern = r'(```.*?```)'
    parts = re.split(code_block_pattern, content, flags=re.DOTALL)

    cleaned_parts = []
    for i, part in enumerate(parts):
        if i % 2 == 0:  # This is a TEXT part
            # Rule 1: Handle custom containers (:::note, :::danger, etc.)
            def admonition_replacer(match):
                return match.group(1)  # Return the captured inner text
            
            cleaned_part = re.sub(
                r':::\s*(?:note|danger|caution|info|tip)\s*(.*?)\s*:::',
                admonition_replacer,
                part,
                flags=re.DOTALL
            )

            # Rule 2: Extract text from markdown links: [text](url) -> text
            cleaned_part = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', cleaned_part)

            # Rule 3: Normalize all remaining whitespace to a single space
            cleaned_part = re.sub(r'\s+', ' ', cleaned_part).strip()
            
            if cleaned_part:
                cleaned_parts.append(cleaned_part)
        else:  # This is a CODE part
            # Rule 4: Standardize code fence: ```['java'] -> ```java
            cleaned_part = re.sub(r"^\`\`\`\[\'(.*?)\'\]", r'```\1', part)
            if cleaned_part:
                cleaned_parts.append(cleaned_part.strip())
                
    return ' '.join(cleaned_parts)

def process_directory_without_merging(input_dir, output_dir):
    """
    Processes all JSON files in the input directory without merging any content objects.
    
    Unlike other cleaners in the project that may merge header objects with content,
    this function only cleans the content field of each JSON object individually,
    preserving the original document structure while improving text formatting.
    
    This approach is specifically tailored for NeoForge documentation which benefits
    from maintaining its original structural organization.
    
    Args:
        input_dir (str): Path to the directory containing JSON files to process.
        output_dir (str): Path to the directory where processed files will be saved.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created output directory: {output_dir}")

    for filename in os.listdir(input_dir):
        if filename.endswith('.json'):
            input_file_path = os.path.join(input_dir, filename)
            output_file_path = os.path.join(output_dir, filename)

            try:
                with open(input_file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                cleaned_data = []
                # Process each item in the list individually
                for item in data:
                    if 'content' in item and isinstance(item['content'], str):
                        # Apply the cleaning function directly to the item's content
                        item['content'] = clean_and_standardize_content(item['content'])
                    cleaned_data.append(item)

                with open(output_file_path, 'w', encoding='utf-8') as f:
                    json.dump(cleaned_data, f, indent=4, ensure_ascii=False)

                print(f"Successfully processed {filename} (without merging) and saved to {output_dir}")

            except Exception as e:
                print(f"An unexpected error occurred while processing {filename}: {e}")

if __name__ == '__main__':
    # --- Configuration ---
    input_directory = 'split_json_data/neogradle_content'
    output_directory = 'clean_split_neogradle_content'

    # --- Execution ---
    if input_directory != 'path/to/your/input_data' and output_directory != 'path/to/your/output_data':
        process_directory_without_merging(input_directory, output_directory)
    else:
        print("Please update the 'input_directory' and 'output_directory' variables in the script.")