"""
Fabric API Documentation Cleaner

This script processes JSON files containing Fabric API documentation chunks,
applying advanced cleaning rules to text while preserving code blocks. It handles
specialized Fabric-specific formatting like admonitions (:::info:::), directives
(@code), and other custom syntax elements while ensuring code examples remain intact.

The cleaning process maintains the educational value of documentation while
standardizing format for improved readability and processing.
"""

import json
import os
import re

def clean_content_advanced(content):
    """
    Cleans text with advanced rules, handling custom directives and containers
    while perfectly preserving code blocks.
    
    This function implements a sophisticated cleaning pipeline that:
    1. Isolates code blocks to protect them from cleaning rules
    2. Processes admonition containers (:::info:::, :::tip:::)
    3. Removes Markdown header IDs and custom directives
    4. Normalizes whitespace in textual content
    5. Preserves all code blocks exactly as they appear

    Args:
        content (str): The raw string content to be cleaned.

    Returns:
        str: The cleaned string with normalized text and preserved code blocks.
    """
    # Pattern to find and capture ```code blocks```. This is our first priority.
    code_block_pattern = r'(```.*?```)'
    parts = re.split(code_block_pattern, content, flags=re.DOTALL)

    cleaned_parts = []
    for i, part in enumerate(parts):
        # Even-indexed parts are TEXT, odd-indexed parts are CODE.
        if i % 2 == 0:
            # This is a text part. Apply all our cleaning rules to it.

            # Rule 1: Handle custom containers (e.g., :::info...:::, :::tip...:::).
            # This regex finds the container, captures the content inside,
            # and we replace the whole container with just its content.
            def admonition_replacer(match):
                # The valuable content is in the first captured group.
                return match.group(1)
            
            cleaned_part = re.sub(
                r':::\s*(?:info|tip)\s*(.*?)\s*:::',
                admonition_replacer,
                part,
                flags=re.DOTALL
            )

            # Rule 2: Remove markdown header IDs, e.g., {#...}
            cleaned_part = re.sub(r'\{#.*?\}', '', cleaned_part)

            # Rule 3: Remove custom directives like @code or @code transcludeWith=...
            cleaned_part = re.sub(r'@code(?: transcludeWith=:::\d+)?', '', cleaned_part)

            # Rule 4: Normalize all remaining whitespace to a single space.
            cleaned_part = re.sub(r'\s+', ' ', cleaned_part).strip()
            
            if cleaned_part:
                cleaned_parts.append(cleaned_part)
        else:
            # This is a code block. Append it as is, without any changes.
            if part:
                cleaned_parts.append(part.strip())

    # Reassemble the cleaned text and untouched code blocks.
    return ' '.join(cleaned_parts)

def clean_json_directory(input_dir, output_dir):
    """
    Reads all JSON files from an input directory, cleans the 'content' field
    of each object using the advanced logic, and saves the results to an
    output directory.
    
    This function processes each JSON file by:
    1. Reading and parsing the JSON data
    2. Applying advanced content cleaning to each object's 'content' field
    3. Preserving all metadata and structural elements
    4. Writing the cleaned data to a corresponding file in the output directory
    
    Error handling is provided for JSON parsing issues and other exceptions.

    Args:
        input_dir (str): The directory containing the JSON files to be cleaned.
        output_dir (str): The directory where the cleaned JSON files will be saved.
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
                for item in data:
                    if 'content' in item and isinstance(item['content'], str):
                        item['content'] = clean_content_advanced(item['content'])
                    cleaned_data.append(item)

                with open(output_file_path, 'w', encoding='utf-8') as f:
                    json.dump(cleaned_data, f, indent=4, ensure_ascii=False)

                print(f"Successfully cleaned {filename} and saved to {output_dir}")

            except json.JSONDecodeError:
                print(f"Error: Could not decode JSON from {filename}. Skipping this file.")
            except Exception as e:
                print(f"An unexpected error occurred while processing {filename}: {e}")

if __name__ == '__main__':
    # --- Configuration ---
    # 1. Set the directory containing your original JSON files.
    input_directory = 'split_json_data/fabric_content'

    # 2. Set the directory where the cleaned JSON files will be saved.
    output_directory = 'clean_split_fabric_content'

    # --- Execution ---
    # Before running, replace the placeholder paths above with the actual paths to your data.
    if input_directory != 'path/to/your/input_data' and output_directory != 'path/to/your/output_data':
        clean_json_directory(input_directory, output_directory)
    else:
        print("Please update the 'input_directory' and 'output_directory' variables in the script.")