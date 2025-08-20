"""
Forge Documentation Cleaner

This script processes JSON files containing Minecraft Forge documentation chunks,
cleaning text content while preserving code blocks. It applies whitespace normalization
to textual content while ensuring code examples remain completely untouched.

The selective cleaning approach respects the structure of technical documentation
where code formatting must be preserved exactly as presented in the original.
"""

import json
import os
import re

def clean_content_selectively(content):
    """
    Cleans only the text outside of code blocks, preserving the code itself.
    It's designed to handle multiple paragraphs and code blocks in one field.
    
    This function implements a content-aware cleaning strategy that:
    1. Identifies and isolates code blocks using regex pattern matching
    2. Applies whitespace normalization only to non-code textual content
    3. Preserves all code blocks in their original format
    4. Reconstructs the content with proper spacing between elements
    
    The approach ensures code examples remain syntactically valid while
    improving the consistency of surrounding explanatory text.

    Args:
        content (str): The raw string content to be cleaned.

    Returns:
        str: The selectively cleaned string with normalized text and preserved code.
    """
    # The pattern finds and captures code blocks (including the backticks).
    # re.DOTALL allows '.' to match newlines, correctly handling multi-line code.
    code_block_pattern = r'(```.*?```)'

    # re.split() with a capturing group keeps the delimiters (the code blocks)
    # in the resulting list, perfectly separating them from the text.
    parts = re.split(code_block_pattern, content, flags=re.DOTALL)

    cleaned_parts = []
    # Iterate through the list of parts.
    # Even-indexed parts are text, odd-indexed parts are code.
    for i, part in enumerate(parts):
        if i % 2 == 0:
            # This is a non-code part (text).
            # Normalize whitespace: replace newlines, tabs, and multiple
            # spaces with a single space.
            cleaned_text = re.sub(r'\s+', ' ', part).strip()
            if cleaned_text:
                cleaned_parts.append(cleaned_text)
        else:
            # This is a code block. We append it as is, without any changes.
            if part:
                cleaned_parts.append(part.strip())

    # Join the cleaned parts back together, using a single space to
    # ensure clean separation between text and code blocks.
    return ' '.join(cleaned_parts)

def clean_json_directory(input_dir, output_dir):
    """
    Reads all JSON files from an input directory, cleans the 'content' field
    of each object, and saves the results to a new, separate output directory.
    The original files are not modified.
    
    This function:
    1. Creates the output directory if it doesn't exist
    2. Processes each JSON file in the input directory
    3. Applies selective content cleaning to each object
    4. Writes cleaned results to corresponding files in the output directory
    5. Provides comprehensive error handling and reporting
    
    The non-destructive approach ensures original data remains untouched
    while creating a cleaned version for further processing.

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
                        item['content'] = clean_content_selectively(item['content'])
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
    input_directory = 'split_json_data/forge_content'

    # 2. Set the directory where the cleaned JSON files will be saved.
    output_directory = 'clean_split_forge_content'

    # --- Execution ---
    # Before running, please replace the placeholder paths above with the actual paths to your data.
    if input_directory != 'path/to/your/input_data' and output_directory != 'path/to/your/output_data':
        clean_json_directory(input_directory, output_directory)
    else:
        print("Please update the 'input_directory' and 'output_directory' variables in the script.")