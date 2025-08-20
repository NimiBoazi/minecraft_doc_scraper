"""
File Size Analysis Tool for ML Data Processing

This script identifies JSON files containing excessively large content fields that may
cause issues during model training or inference. It recursively examines all JSON files
in a specified directory structure, analyzes token counts using a language model tokenizer,
and flags files exceeding a configurable token threshold by renaming them.

The flagged files can then be easily identified for manual review and optimization.
"""

import os
import json
from transformers import AutoTokenizer

# ==============================================================================
# --- CONFIGURATION ---
# ==============================================================================
# Root directory to recursively scan for JSON files
ROOT_DATA_DIR = "unedited_json_data" 

# Maximum allowed token count for a 'content' field (exceeding this will flag the file)
TOKEN_LIMIT = 1024

# Hugging Face tokenizer model for accurate token counting
TOKENIZER_NAME = "mistralai/Mistral-7B-v0.1"
# ==============================================================================


def flag_oversized_files_recursively():
    """
    Identifies and flags JSON files containing content fields that exceed a token limit.
    
    This function:
    1. Loads a neural network tokenizer to accurately count tokens
    2. Recursively traverses all subdirectories in the configured root path
    3. Processes each JSON file to identify oversized content chunks
    4. Renames files containing oversized chunks by prepending 'flag_' to the filename
    5. Provides summary statistics of the processing operation
    
    Returns:
        None: Results are displayed via console output and file renaming.
        
    Raises:
        Various exceptions that are caught and reported during processing.
    """
    # --- Step 1: Load the tokenizer ---
    print(f"Loading tokenizer: '{TOKENIZER_NAME}'...")
    try:
        tokenizer = AutoTokenizer.from_pretrained(TOKENIZER_NAME)
        print("Tokenizer loaded successfully.")
    except Exception as e:
        print(f"FATAL: Could not load the tokenizer. Please check your internet connection")
        print(f"and make sure the model name '{TOKENIZER_NAME}' is correct. Error: {e}")
        return

    # --- Step 2: Check the root directory ---
    if not os.path.isdir(ROOT_DATA_DIR):
        print(f"FATAL: The specified root directory was not found: '{ROOT_DATA_DIR}'")
        return
        
    print(f"\nScanning all subdirectories within '{ROOT_DATA_DIR}' for chunks over {TOKEN_LIMIT} tokens...")
    files_checked = 0
    files_flagged = 0

    # --- Step 3: Use os.walk() to iterate through all directories and files ---
    # 'root' is the current folder path, 'dirs' is a list of subfolders in root,
    # and 'files' is a list of files in root.
    for root, dirs, files in os.walk(ROOT_DATA_DIR):
        for filename in files:
            # Process only JSON files and ignore already flagged files
            if filename.endswith(".json") and not filename.startswith("flag_"):
                files_checked += 1
                file_path = os.path.join(root, filename)
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    needs_flagging = False
                    # The data is a list of chunks, so we check each one
                    for chunk in data:
                        content = chunk.get("content")
                        if content:
                            token_count = len(tokenizer.encode(content))
                            if token_count > TOKEN_LIMIT:
                                # Use relative path for clearer logging
                                relative_path = os.path.relpath(file_path, ROOT_DATA_DIR)
                                print(f"  -> FOUND oversized chunk in '{relative_path}' (size: {token_count} tokens). Flagging file.")
                                needs_flagging = True
                                break # No need to check other chunks in this file
                    
                    # --- Step 4: Rename the file in its original directory if needed ---
                    if needs_flagging:
                        new_filename = f"flag_{filename}"
                        new_filepath = os.path.join(root, new_filename)
                        os.rename(file_path, new_filepath)
                        print(f"     Renamed to '{new_filename}' in its folder.")
                        files_flagged += 1

                except json.JSONDecodeError:
                    print(f"  -> ERROR: Could not parse JSON in file '{file_path}'. Skipping.")
                except Exception as e:
                    print(f"  -> ERROR: An unexpected error occurred with file '{file_path}': {e}")
    
    # --- Step 5: Print summary ---
    print("\n--- Scan Complete ---")
    print(f"Total files checked: {files_checked}")
    print(f"Total files flagged: {files_flagged}")
    if files_flagged > 0:
        print(f"\nYou can now search for files starting with 'flag_' in the '{ROOT_DATA_DIR}' directory and its subfolders to fix them manually.")
    else:
        print("No oversized chunks were found in any subdirectories.")


if __name__ == "__main__":
    flag_oversized_files_recursively()