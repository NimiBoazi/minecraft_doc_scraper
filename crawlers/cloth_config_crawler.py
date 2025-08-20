"""
Cloth Config Documentation Crawler

This script locates and processes Markdown files from the Cloth Config documentation,
converting them into structured JSON chunks using a specialized parser.
The output can be used for data processing, knowledge base creation, or training datasets.
"""

import os
import json
from cloth_config_parser import parse_cloth_config_md

# Configuration Constants
SOURCE_DIR = "library_docs/cloth_config_docs"  # Directory containing Cloth Config documentation
OUTPUT_DIR = "cloth_config_content"            # Destination directory for processed JSON files

def main():
    """
    Main function that orchestrates the crawling and parsing process.
    
    Workflow:
    1. Validates source directory existence
    2. Creates output directory if needed
    3. Processes each Markdown file in the source directory
    4. Saves parsed content as JSON
    """
    if not os.path.isdir(SOURCE_DIR):
        print(f"Error: Source directory '{SOURCE_DIR}' not found.")
        print("Please run the download script first.")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Output will be saved to the '{OUTPUT_DIR}' directory.")

    md_files_found = 0
    print(f"\n--- Starting scan of '{SOURCE_DIR}' for Markdown files... ---")

    # Process each Markdown file in source directory (sorted for consistent output)
    for filename in sorted(os.listdir(SOURCE_DIR)):
        if filename.endswith(".md"):
            md_files_found += 1
            file_path = os.path.join(SOURCE_DIR, filename)
            
            print(f"Processing: {file_path}")
            try:
                # Parse the Markdown file into structured chunks
                chunks = parse_cloth_config_md(file_path)
                
                if chunks:
                    # Generate output filename from the input filename
                    base_name = os.path.splitext(filename)[0] # Get the first part of the tuple
                    output_filename = f"{base_name}.json"
                    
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