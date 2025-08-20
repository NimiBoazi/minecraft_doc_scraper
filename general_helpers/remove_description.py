"""
Description Field Removal Utility

This script recursively processes JSON files to remove the 'description' field
from the metadata of each content chunk. This cleanup step helps standardize
the metadata structure and reduce redundancy in the dataset.

The script is designed to:
1. Recursively traverse a directory structure
2. Process all JSON files in each directory
3. Remove the 'description' field from each chunk's metadata
4. Save the modified data back to the original files

Warning: This script modifies files in place. Backup your data before running.
"""

import json
import os

def remove_nested_description_field(file_path):
    """
    Removes the 'description' field from metadata in a JSON file.
    
    This function reads a JSON file containing an array of content chunks,
    removes the 'description' field from each chunk's metadata object,
    and writes the modified data back to the same file.
    
    Args:
        file_path (str): Absolute path to the JSON file to process
        
    Returns:
        bool: True if the file was modified, False otherwise
        
    Raises:
        json.JSONDecodeError: If the file contains invalid JSON
        Exception: For other unexpected errors during processing
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if not isinstance(data, list):
            return False

        objects_changed = 0
        for item in data:
            # --- CORRECTED LOGIC ---
            # 1. Check if the item is a dictionary and has a 'metadata' key.
            # 2. Check if the 'metadata' value is also a dictionary.
            # 3. Check if 'description' is a key within that 'metadata' dictionary.
            if isinstance(item, dict) and isinstance(item.get('metadata'), dict) and 'description' in item['metadata']:
                # If all checks pass, delete the key.
                del item['metadata']['description']
                objects_changed += 1

        if objects_changed > 0:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            print(f"  -> Modified {os.path.basename(file_path)} (removed {objects_changed} nested 'description' fields)")
            return True
        else:
            return False

    except json.JSONDecodeError:
        print(f"  -> Warning: Could not decode JSON from {os.path.basename(file_path)}. Skipping.")
        return False
    except Exception as e:
        print(f"  -> Error: An unexpected error occurred with {os.path.basename(file_path)}: {e}")
        return False


def process_directory_recursively(root_dir):
    """
    Recursively processes all JSON files in a directory structure.
    
    This function:
    1. Walks through the directory tree starting from root_dir
    2. Finds all JSON files in each directory
    3. Calls remove_nested_description_field on each file
    4. Tracks statistics on files found and modified
    
    Args:
        root_dir (str): Path to the root directory to start processing from
        
    Returns:
        None: Results are displayed via console output
    """
    abs_root_dir = os.path.abspath(root_dir)

    if not os.path.isdir(abs_root_dir):
        print(f"Error: The specified directory does not exist: {abs_root_dir}")
        return

    print(f"Starting recursive scan in: {abs_root_dir}\n")
    
    total_files_found = 0
    total_files_modified = 0

    for dirpath, _, filenames in os.walk(abs_root_dir):
        json_files = [f for f in filenames if f.endswith('.json')]
        if not json_files:
            continue

        print(f"Scanning directory: {dirpath}")
        
        for filename in json_files:
            full_path = os.path.join(dirpath, filename)
            total_files_found += 1
            
            if remove_nested_description_field(full_path):
                total_files_modified += 1
    
    print("\n--------------------")
    print("Processing Complete.")
    print(f"Total JSON files found: {total_files_found}")
    print(f"Total JSON files modified: {total_files_modified}")
    print("--------------------")


if __name__ == '__main__':
    # --- Configuration ---
    # !!! IMPORTANT !!!
    # This path MUST point to the top-level folder that contains
    # all the other directories with your JSON files.
    #
    # PLEASE BACK UP YOUR DATA BEFORE RUNNING. THIS SCRIPT MODIFIES FILES IN PLACE.
    
    target_directory = 'split_json_data'  # Directory containing JSON files to process

    # --- Execution ---
    if target_directory != 'path/to/your/main_data_folder':
        process_directory_recursively(target_directory)
    else:
        print("Please update the 'target_directory' variable in the script to point to your main data folder.")