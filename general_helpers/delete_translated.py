"""
Translated Files Manager

This script identifies and relocates files containing the word 'translated' in their filename.
Rather than permanently deleting these files, it moves them to a designated subfolder,
providing a safe way to clean up datasets while preserving the original content.
"""

import os
import shutil

# Configuration Section
# Set the full path to the directory you want to clean up.
# Windows example: r"C:\Users\YourUser\Documents\My Files"
# macOS/Linux example: "/Users/YourUser/Documents/My Files"
target_directory = r"unedited_json_data/fabric_content"

# ----------------------

# Search criteria and destination settings
keyword = 'translated'  # The keyword to identify files to be moved
deleted_files_folder = 'deleted files'  # Destination subfolder name

# --- Validation and Execution Logic ---

# Validate configuration settings
if target_directory == r"PASTE_YOUR_DIRECTORY_PATH_HERE":
    print("Error: Please edit the 'target_directory' variable in the script file.")
    print("It is currently set to the default placeholder value.")
    exit() # Stop the script

# Verify target directory existence
if not os.path.isdir(target_directory):
    print(f"Error: The directory '{target_directory}' does not exist.")
    exit() # Stop the script

# Define the destination path for moved files
deleted_files_path = os.path.join(target_directory, deleted_files_folder)

try:
    # Create destination folder if it doesn't exist
    os.makedirs(deleted_files_path, exist_ok=True)
    print(f"Directory '{deleted_files_folder}' created or already exists in '{target_directory}'.")

    # Retrieve all items from the target directory
    items_in_directory = os.listdir(target_directory)

    # Track which files are processed
    moved_files = []

    # Process each item in the directory
    for item in items_in_directory:
        # Get the full path of the current item
        source_path = os.path.join(target_directory, item)
        
        # Only process files (not directories) that contain our keyword
        if keyword in item and os.path.isfile(source_path):
            destination_path = os.path.join(deleted_files_path, item)

            # Move matching files to the destination folder
            shutil.move(source_path, destination_path)
            moved_files.append(item)

    # Report results to the user
    if moved_files:
        print("\nThe following files have been moved to the 'deleted files' folder:")
        for moved_file in moved_files:
            print(f"- {moved_file}")
    else:
        print(f"\nNo files containing the word '{keyword}' were found in '{target_directory}'.")

except Exception as e:
    print(f"An error occurred: {e}")