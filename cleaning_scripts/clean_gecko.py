"""
GeckoLib Documentation Cleaner

This script processes JSON files containing GeckoLib documentation chunks,
implementing a two-stage cleaning process:
1. Structural optimization by merging header-only objects with their content
2. Content cleaning by normalizing text while preserving code blocks

The approach improves document readability by combining short header chunks
with their related content while maintaining the integrity of code examples.
"""

import json
import os
import re

def merge_and_clean_json_data(data):
    """
    Performs a two-stage cleaning process: first merges header-only objects,
    then cleans the content of the remaining objects.
    
    Stage 1: Structural Optimization
    - Identifies short "header-only" objects (under 50 characters)
    - Merges each header with its following content object
    - Preserves metadata from the content object (typically more specific)
    
    Stage 2: Content Cleaning
    - Processes text to normalize formatting
    - Preserves code blocks in their original format
    - Standardizes presentation for improved readability

    Args:
        data (list): A list of JSON objects representing documentation chunks.

    Returns:
        list: A new list of fully cleaned and merged JSON objects.
    """
    
    # --- Stage 1: Merge Header-Only Objects ---
    
    # Define what constitutes a "header-only" object to be merged
    HEADER_MAX_LENGTH = 50 

    merged_data = []
    i = 0
    while i < len(data):
        current_obj = data[i]
        
        # Check if the current object is a header and if there's a next object to merge into
        is_header = (
            'content' in current_obj and
            len(current_obj['content']) <= HEADER_MAX_LENGTH and
            '```' not in current_obj['content'] and
            (i + 1) < len(data) # Ensure there is a next object
        )

        if is_header:
            # This is a header object. Merge it with the next one.
            header_content = current_obj['content'].strip()
            next_obj = data[i + 1]
            
            # Prepend the header content to the next object's content
            if 'content' in next_obj:
                next_obj['content'] = f"{header_content}. {next_obj['content']}"
            else:
                next_obj['content'] = header_content

            # The merged object (which is the modified next_obj) is what we keep.
            # We use its metadata as it's typically more specific.
            merged_data.append(next_obj)
            
            # Skip the next object in the original list since we've already processed it
            i += 2
        else:
            # This is not a header object, so just add it to our list
            merged_data.append(current_obj)
            i += 1

    # --- Stage 2: Clean Content of a Finalized List ---
    
    final_cleaned_data = []
    for obj in merged_data:
        if 'content' in obj and isinstance(obj['content'], str):
            obj['content'] = clean_and_standardize_content(obj['content'])
        final_cleaned_data.append(obj)
        
    return final_cleaned_data

def clean_and_standardize_content(content):
    """
    Cleans and standardizes text content while preserving code blocks.
    
    This function processes content in two distinct ways:
    1. For regular text: Extracts text from markdown links and normalizes whitespace
    2. For code blocks: Standardizes the code fence syntax while preserving the code content
    
    The function uses regex pattern splitting to separate code blocks from regular text,
    allowing each part to be processed with appropriate rules.
    
    Args:
        content (str): The raw content string to be cleaned.
        
    Returns:
        str: The cleaned and standardized content.
    """
    code_block_pattern = r'(```.*?```)'
    parts = re.split(code_block_pattern, content, flags=re.DOTALL)

    cleaned_parts = []
    for i, part in enumerate(parts):
        if i % 2 == 0: # This is a TEXT part
            # Rule 1: Extract text from markdown links: [text](url) -> text
            cleaned_part = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', part)
            # Rule 2: Normalize whitespace
            cleaned_part = re.sub(r'\s+', ' ', cleaned_part).strip()
            if cleaned_part:
                cleaned_parts.append(cleaned_part)
        else: # This is a CODE part
            # Rule 3: Standardize code fence: ```['java'] -> ```java
            cleaned_part = re.sub(r"^\`\`\`\[\'(.*?)\'\]", r'```\1', part)
            if cleaned_part:
                cleaned_parts.append(cleaned_part.strip())
                
    return ' '.join(cleaned_parts)

def process_directory(input_dir, output_dir):
    """
    Processes all JSON files in the input directory and saves cleaned results to the output directory.
    
    This function:
    1. Creates the output directory if it doesn't exist
    2. Iterates through all JSON files in the input directory
    3. Applies the full merge-and-clean process to each file
    4. Saves the cleaned data to the output directory with the same filename
    5. Handles errors gracefully with informative error messages
    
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

                # Apply the full two-stage process
                final_data = merge_and_clean_json_data(data)

                with open(output_file_path, 'w', encoding='utf-8') as f:
                    json.dump(final_data, f, indent=4, ensure_ascii=False)

                print(f"Successfully processed {filename} and saved to {output_dir}")

            except Exception as e:
                print(f"An unexpected error occurred while processing {filename}: {e}")

if __name__ == '__main__':
    # --- Configuration ---
    input_directory = 'split_json_data/geckolib_content'
    output_directory = 'clean_split_geckolib_content'

    # --- Execution ---
    if input_directory != 'path/to/your/input_data' and output_directory != 'path/to/your/output_data':
        process_directory(input_directory, output_directory)
    else:
        print("Please update the 'input_directory' and 'output_directory' variables in the script.")