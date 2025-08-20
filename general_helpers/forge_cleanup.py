"""
Forge Metadata Standardization Utility

This script standardizes the metadata schema for all JSON files in the 'forge_content' directory.
It performs the following transformations on each chunk's metadata:
1. Renames 'source_url' field to 'source_file'
2. Adds an empty 'description' field if not present
3. Sets the 'framework' field to "Forge"

This standardization ensures consistency across all Forge documentation chunks
for downstream processing and analysis.
"""

import os
import json

# --- Configuration ---
# Directory containing the JSON files to standardize
TARGET_DIR = "forge_content"

def standardize_forge_chunk(chunk: dict) -> dict:
    """
    Standardizes a single chunk's metadata according to the project schema.
    
    This function ensures each chunk has a consistent metadata structure by
    transforming field names, adding required fields, and standardizing
    framework information.
    
    Args:
        chunk (dict): The original chunk dictionary containing content and metadata
        
    Returns:
        dict: A new chunk dictionary with standardized metadata
    """
    # Make sure we don't modify the original chunk in-place while iterating
    updated_chunk = chunk.copy()
    metadata = updated_chunk.get("metadata", {})

    # 1. Change 'source_url' to 'source_file'
    if "source_url" in metadata:
        metadata["source_file"] = metadata.pop("source_url")

    # 2. Add a 'description' field if it doesn't exist
    if "description" not in metadata:
        metadata["description"] = ""

    # 3. Set the 'framework' to "Forge"
    metadata["framework"] = "Forge"
    
    # Put the updated metadata back into the chunk
    updated_chunk["metadata"] = metadata
    
    return updated_chunk

def main():
    """
    Main function that processes all JSON files in the target directory.
    
    This function:
    1. Finds all JSON files in the specified directory structure
    2. Processes each file to standardize chunk metadata
    3. Writes the updated data back to the original files
    4. Provides a summary of the standardization process
    
    Raises:
        FileNotFoundError: If the target directory doesn't exist
        JSONDecodeError: If a JSON file can't be parsed
    """
    if not os.path.isdir(TARGET_DIR):
        print(f"Error: Target directory '{TARGET_DIR}' not found.")
        print("Please make sure this script is in the same parent directory as 'forge_content'.")
        return

    print(f"--- Starting standardization process for '{TARGET_DIR}' ---")
    
    files_processed = 0
    chunks_updated = 0

    # Walk through the directory to find all .json files
    for root, dirs, files in os.walk(TARGET_DIR):
        for filename in files:
            if filename.endswith(".json"):
                file_path = os.path.join(root, filename)
                print(f"Processing: {file_path}")
                
                try:
                    # Read the existing JSON data
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)

                    # Create a new list to hold the updated chunks
                    updated_data = []
                    # Ensure data is a list of chunks
                    if isinstance(data, list):
                        for chunk in data:
                            updated_chunk = standardize_forge_chunk(chunk)
                            updated_data.append(updated_chunk)
                            chunks_updated += 1
                    else:
                        print(f"  Warning: File does not contain a list of chunks. Skipping.")
                        continue
                        
                    # Write the standardized data back to the same file
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(updated_data, f, indent=4, ensure_ascii=False)
                    
                    files_processed += 1

                except json.JSONDecodeError:
                    print(f"  Error: Could not decode JSON from {file_path}. Skipping.")
                except Exception as e:
                    print(f"  Error: An unexpected error occurred with {file_path}. Reason: {e}")

    print(f"\n--- Process complete. ---")
    print(f"Successfully processed {files_processed} files.")
    print(f"Updated a total of {chunks_updated} chunks.")


if __name__ == '__main__':
    main()