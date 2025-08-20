"""
High-Level Objects CSV Filter

This script identifies and extracts objects from a dataset that have exactly 4 'high' level 
queries and no 'mid' level queries. This filtering is useful for isolating high-quality,
comprehensive entries that cover all necessary high-level aspects of a topic.
"""

import csv
from collections import defaultdict

def filter_high_level_objects(input_filename, output_filename):
    """
    Filters a CSV dataset to extract only objects with exactly 4 'high' level queries.
    
    This function performs a two-pass algorithm:
    1. First pass: Count the occurrences of each level type per object
    2. Second pass: Extract only the objects that match our criteria
    
    Args:
        input_filename (str): The path to the original CSV data file.
        output_filename (str): The path where the filtered CSV file will be saved.
    """
    # --- Step 1: First Pass - Analyze all objects ---
    # We use a defaultdict to easily count levels for each object_id
    object_profiles = defaultdict(lambda: defaultdict(int))
    
    try:
        with open(input_filename, mode='r', newline='', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            # Validate required column presence before processing
            if 'object_id' not in reader.fieldnames or 'level' not in reader.fieldnames:
                print(f"Error: Input file '{input_filename}' must contain 'object_id' and 'level' columns.")
                return

            # Accumulate counts of each level type for each object
            for row in reader:
                obj_id = row['object_id']
                level = row['level']
                object_profiles[obj_id][level] += 1
                
    except FileNotFoundError:
        print(f"Error: The file '{input_filename}' was not found.")
        return
    except Exception as e:
        print(f"An error occurred during the first pass: {e}")
        return

    # --- Step 2: Identify the target object_id's ---
    # Select objects meeting our specific criteria: exactly 4 'high' level entries and 0 'mid'
    high_level_only_ids = set()
    for obj_id, levels in object_profiles.items():
        if levels.get('high', 0) == 4 and levels.get('mid', 0) == 0:
            high_level_only_ids.add(obj_id)
            
    if not high_level_only_ids:
        print("No objects with exactly 4 'high' level queries were found.")
        return

    print(f"Found {len(high_level_only_ids)} objects that match the criteria.")

    # --- Step 3: Second Pass - Write the filtered data ---
    try:
        with open(input_filename, mode='r', newline='', encoding='utf-8') as infile, \
             open(output_filename, mode='w', newline='', encoding='utf-8') as outfile:
            
            reader = csv.reader(infile)
            writer = csv.writer(outfile)
            
            # Preserve the original header structure
            header = next(reader)
            writer.writerow(header)
            
            # Extract only rows for our filtered object IDs
            rows_written = 0
            for row in reader:
                # Assuming 'object_id' is the first column (index 0)
                if row and row[0] in high_level_only_ids:
                    writer.writerow(row)
                    rows_written += 1
            
            print(f"Successfully wrote {rows_written} rows to '{output_filename}'.")

    except Exception as e:
        print(f"An error occurred during the second pass: {e}")


# Main execution block
if __name__ == "__main__":
    # Configuration constants
    input_csv = 'enriched_minecraft_rag_data.csv'  # Source dataset with mixed level queries
    output_csv = 'filtered_high_level_objects.csv' # Destination for filtered objects
    
    # Execute the filtering process
    filter_high_level_objects(input_csv, output_csv)