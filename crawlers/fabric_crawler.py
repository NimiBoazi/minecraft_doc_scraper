"""
Fabric Documentation Crawler

This script traverses a directory of Fabric documentation Markdown files,
processes each file using a specialized parser, and outputs structured JSON
content that preserves the documentation's organization and context.

The crawler handles file path normalization, metadata generation, and output
organization for downstream data processing tasks.
"""

import os
import json
from fabric_parser import parse_markdown_file

# Configuration Constants
TARGET_DIR = "library_docs/fabric-docs"  # Source directory containing Fabric documentation
FRAMEWORK_NAME = "Fabric"                # Framework identifier for metadata
OUTPUT_DIR = "fabric_content"            # Destination directory for processed JSON files


def main():
    """
    Orchestrates the crawling and parsing process for Fabric documentation.
    
    Workflow:
    1. Validates source directory existence
    2. Creates output directory if needed
    3. Recursively scans for Markdown files
    4. Processes each file with the specialized parser
    5. Normalizes output paths and saves structured JSON
    """
    # Validate that the target directory exists
    if not os.path.isdir(TARGET_DIR):
        print(f"Error: The specified target directory '{TARGET_DIR}' was not found.")
        print("Please make sure the folder exists and the TARGET_DIR variable is set correctly.")
        return

    # Create the output directory if it doesn't exist
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Targeting directory: '{TARGET_DIR}'")
    print(f"Output will be saved to: '{OUTPUT_DIR}'\n")

    md_files_found = 0
    print(f"--- Starting Scan ---")

    # Walk through the target directory recursively
    for root, dirs, files in os.walk(TARGET_DIR):
        # Skip version control directories
        if '.git' in dirs:
            dirs.remove('.git')
        
        for filename in files:
            if filename.endswith(".md"):
                md_files_found += 1
                file_path = os.path.join(root, filename)
                
                print(f"Processing: {file_path}")

                try:
                    # Process each Markdown file with the specialized parser
                    # TARGET_DIR is passed as base path for code reference resolution
                    chunks = parse_markdown_file(file_path, TARGET_DIR, FRAMEWORK_NAME)
                    
                    if chunks:
                        # Generate normalized output path from relative file location
                        relative_path = os.path.relpath(file_path, TARGET_DIR)
                        base_filename = os.path.splitext(relative_path)[0]
                        output_filename = base_filename.replace(os.path.sep, '_') + '.json'
                        output_filepath = os.path.join(OUTPUT_DIR, output_filename)
                        
                        # Save structured content as JSON with UTF-8 encoding
                        with open(output_filepath, 'w', encoding='utf-8') as f:
                            json.dump(chunks, f, indent=4, ensure_ascii=False)
                        
                        print(f"  -> Success: Parsed into {len(chunks)} chunks. Saved to '{output_filepath}'\n")
                    else:
                        print("  -> Info: No content chunks were generated for this file.\n")

                except Exception as e:
                    print(f"  -> ERROR: Failed to process file. Reason: {e}\n")

    # Report summary statistics
    print(f"--- Scan Complete. Processed {md_files_found} Markdown files. ---")

if __name__ == '__main__':
    main()