"""
Cardinal Components API Documentation Crawler

This script traverses the Cardinal Components API wiki repository, identifies all
Markdown documentation files, and processes them using a specialized parser.
The parsed content is then saved as structured JSON data for downstream applications.

Author: [Your Name]
Last Updated: August 20, 2025
"""

import os
import json

# Import the specialized parser for Cardinal Components API documentation
from cardinal_components_parser import parse_cardinal_components_md

# Configuration Constants
SOURCE_DIR = "Cardinal-Components-API.wiki"  # Source directory containing the cloned wiki
OUTPUT_DIR = "cardinal_components_content"   # Destination directory for processed JSON files

def main():
    """
    Main function that orchestrates the crawling and parsing process.
    
    Workflow:
    1. Validates source directory existence
    2. Creates output directory if needed
    3. Recursively traverses source directory for Markdown files
    4. Parses each file and saves the structured output as JSON
    5. Reports processing statistics
    """
    # Validate source directory existence
    if not os.path.isdir(SOURCE_DIR):
        print(f"Error: Source directory '{SOURCE_DIR}' not found.")
        print("Please clone the Cardinal Components wiki first.")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Output will be saved to the '{OUTPUT_DIR}' directory.")

    md_files_found = 0
    print(f"\n--- Starting scan of '{SOURCE_DIR}' for Markdown files... ---")

    # Traverse the directory structure recursively
    # os.walk yields a 3-tuple: (dirpath, dirnames, filenames)
    for root, dirs, files in os.walk(SOURCE_DIR):
        # Exclude version control directories from processing
        if '.git' in dirs:
            dirs.remove('.git')

        for filename in sorted(files):  # Process files in a deterministic order
            if filename.endswith(".md"):
                md_files_found += 1
                file_path = os.path.join(root, filename)
                
                print(f"Processing: {file_path}")
                try:
                    # Parse the Markdown file into structured chunks
                    chunks = parse_cardinal_components_md(file_path)
                    
                    if chunks:
                        # Generate a normalized output filename and save the parsed content
                        relative_path = os.path.relpath(file_path, SOURCE_DIR)
                        output_filename = os.path.splitext(relative_path)[0].replace(os.path.sep, '_') + '.json'
                        output_filepath = os.path.join(OUTPUT_DIR, output_filename)
                        
                        with open(output_filepath, 'w', encoding='utf-8') as f:
                            json.dump(chunks, f, indent=4, ensure_ascii=False)
                        print(f"  -> Successfully parsed into {len(chunks)} chunks. Saved to '{output_filepath}'\n")
                    else:
                        print(f"  -> No chunks generated for this file.\n")

                except Exception as e:
                    # Log exceptions without duplicating error messages
                    print(f"  -> An error occurred while processing this file. Reason: {e}\n")

    print(f"--- Scan complete. Processed {md_files_found} Markdown files. ---")


if __name__ == '__main__':
    main()