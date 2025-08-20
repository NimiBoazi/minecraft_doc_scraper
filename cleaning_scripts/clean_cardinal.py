"""
Cardinal Components API Documentation Cleaner

This script processes JSON files containing Cardinal Components API documentation chunks,
cleaning text content while preserving code blocks. It normalizes whitespace in text
while ensuring code examples remain untouched for accurate documentation.

The cleaning process carefully separates code blocks from regular text to apply
appropriate cleaning rules to each content type.
"""

import json
import os
import re

def clean_content_selectively(content):
    """
    Cleans only the text outside of code blocks, preserving the code itself.
    
    This function uses regex to identify and protect code blocks while applying
    whitespace normalization to surrounding text. It preserves the structural
    integrity of code examples while making text more consistent.

    Args:
        content (str): The raw string content to be cleaned.

    Returns:
        str: The cleaned string with normalized text and preserved code blocks.
    """
    # The pattern finds and captures code blocks (including the backticks).
    # The re.DOTALL flag allows '.' to match newlines, correctly handling multi-line code blocks.
    code_block_pattern = r'(```.*?```)'

    # re.split() with a capturing group keeps the delimiters (the code blocks) in the list.
    parts = re.split(code_block_pattern, content, flags=re.DOTALL)

    cleaned_parts = []
    # Iterate through the list of parts.
    # Even-indexed parts are text, odd-indexed parts are code.
    for i, part in enumerate(parts):
        if i % 2 == 0:
            # This is a non-code part (text).
            # Normalize whitespace: replace newlines, tabs, etc., with a single space.
            cleaned_text = re.sub(r'\s+', ' ', part).strip()
            if cleaned_text:
                cleaned_parts.append(cleaned_text)
        else:
            # This is a code block. Append it as is, without any changes.
            # We strip to remove potential leading/trailing whitespace around the block itself
            # that re.split might leave, but the internal content is untouched.
            if part:
                cleaned_parts.append(part.strip())

    # Join the cleaned parts back together, ensuring a single space
    # between text and code blocks for clean separation.
    return ' '.join(cleaned_parts)

def clean_json_directory(input_dir, output_dir):
    """
    Cleans the 'content' field of all JSON files in a directory
    by applying cleaning logic only to non-code text.
    
    This function:
    1. Reads all JSON files from the specified input directory
    2. Cleans the 'content' field in each object using selective cleaning
    3. Preserves all other data and structure
    4. Writes the cleaned data to a new directory

    Args:
        input_dir (str): The directory containing the JSON files to be cleaned.
        output_dir (str): The directory where the cleaned JSON files will be saved.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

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
    # Set the directory containing your JSON files
    input_directory = 'split_json_data/cloth_config_content'
    # Set the directory where you want to save the cleaned JSON files
    output_directory = 'clean_split_cloth_config_content'

    # --- Execution ---
    # Before running, make sure to replace the placeholder paths above with the actual paths.
    if input_directory != 'path/to/your/input_data' and output_directory != 'path/to/your/output_data':
        clean_json_directory(input_directory, output_directory)
    else:
        print("Please update the 'input_directory' and 'output_directory' variables in the script.")