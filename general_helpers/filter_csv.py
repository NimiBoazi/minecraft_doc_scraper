import pandas as pd

def process_and_update_csv(original_csv_path: str, other_csv_path: str, output_csv_path: str):
    """
    Processes CSV files to filter out queries for objects with insufficient content.
    
    This function compares two CSV files, identifies objects with content below a
    threshold length (30 words), and removes the query field for those objects in
    the output CSV. This helps eliminate low-quality data points that wouldn't
    provide meaningful information for training or analysis.
    
    Args:
        original_csv_path (str): Path to the original CSV containing object data with queries.
        other_csv_path (str): Path to the CSV containing content to evaluate against the threshold.
        output_csv_path (str): Path where the filtered CSV will be saved.
        
    Returns:
        None: Results are written to the output file specified by output_csv_path.
        
    Raises:
        FileNotFoundError: If either input file cannot be located.
        Exception: For other unexpected errors during processing.
    """
    try:
        # Step 1: Load both CSV files into pandas DataFrames.
        df_original = pd.read_csv(original_csv_path)
        df_other = pd.read_csv(other_csv_path)

        # Create a copy of the original dataframe to modify. This ensures the
        # original file's in-memory representation is not changed.
        df_modified = df_original.copy()

        # Step 2: Identify object_ids that are present in both files.
        # We only need to check the unique IDs from the 'other' file.
        common_ids = set(df_original['object_id']).intersection(set(df_other['object_id']))

        # Step 3: Find which of the common objects have content less than 30 words.
        ids_to_clear_query = []
        for obj_id in common_ids:
            # Get the content for the current object_id from the 'other' dataframe.
            # We assume the content is the same for all rows with the same object_id,
            # so we only need to check the first instance.
            content_series = df_other[df_other['object_id'] == obj_id]['content']
            if not content_series.empty:
                content = str(content_series.iloc[0])
                word_count = len(content.split())

                # Check if the word count is less than 30.
                if word_count < 30:
                    ids_to_clear_query.append(obj_id)

        # Step 4: For the identified objects, erase the 'query' field in the copied dataframe.
        if ids_to_clear_query:
            # Create a boolean mask to select all rows with the target object_ids.
            mask = df_modified['object_id'].isin(ids_to_clear_query)
            # Set the 'query' for these rows to an empty string.
            df_modified.loc[mask, 'query'] = ''
            print(f"Cleared queries for object_ids: {ids_to_clear_query}")
        else:
            print("No objects met the criteria for clearing the query field.")

        # Step 5: Save the modified dataframe to a new CSV file.
        df_modified.to_csv(output_csv_path, index=False)
        print(f"Processing complete. The modified data has been saved to '{output_csv_path}'")

    except FileNotFoundError as e:
        print(f"Error: {e}. Please ensure file paths are correct.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

# --- Main execution block ---
if __name__ == '__main__':
    # Input and output file paths for the filtering operation
    original_file_path = 'enriched_minecraft_rag_data.csv'  # Contains original object data with queries
    other_file_path = 'filtered_high_level_objects.csv'     # Contains content to check against threshold
    output_file_path = 'filtered_enriched_minecraft_rag_data.csv'  # Where filtered results will be saved

    # Execute the filtering process
    process_and_update_csv(original_file_path, other_file_path, output_file_path)