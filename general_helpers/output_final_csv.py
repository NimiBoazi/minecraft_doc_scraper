"""
Final CSV Output Generator

This script filters a CSV file to include only rows with non-empty queries, which
prepares the data for training or other downstream tasks. It removes entries that
don't have valid query information, reducing noise in the dataset.
"""

import pandas as pd
import numpy as np # pandas often uses numpy for its NaN representation

def filter_non_empty_queries(input_csv_path: str, output_csv_path: str):
    """
    Creates a filtered CSV containing only rows with non-empty query fields.
    
    This function reads a CSV file, filters out rows where the 'query' field is empty
    or contains only whitespace, and writes the filtered data to a new CSV file.
    This is typically the final step in preparing data for training.
    
    Args:
        input_csv_path (str): Path to the input CSV file to filter
        output_csv_path (str): Path where the filtered CSV will be saved
        
    Returns:
        None: Results are written to the output file and progress is displayed via print statements
        
    Raises:
        FileNotFoundError: If the input file cannot be found
        KeyError: If the input CSV does not contain a 'query' column
        Exception: For other unexpected errors during processing
    """
    try:
        # Step 1: Load the input CSV file into a pandas DataFrame.
        df = pd.read_csv(input_csv_path)
        print(f"Successfully loaded '{input_csv_path}'. Found {len(df)} total rows.")

        # Step 2: Filter the DataFrame to keep rows where the 'query' column is not empty.
        # We check for both null values (like NaN) and empty strings.
        # The .str.strip() is used to also treat queries with only whitespace as empty.
        initial_rows = len(df)
        filtered_df = df[df['query'].notna() & (df['query'].str.strip() != '')]
        final_rows = len(filtered_df)
        
        print(f"Filtered out {initial_rows - final_rows} rows with empty queries.")

        # Step 3: Save the filtered DataFrame to the new CSV file.
        filtered_df.to_csv(output_csv_path, index=False)
        print(f"Processing complete. Saved {final_rows} rows to '{output_csv_path}'.")

    except FileNotFoundError:
        print(f"Error: The file '{input_csv_path}' was not found. Please check the path.")
    except KeyError:
        print(f"Error: The CSV file must contain a 'query' column.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

# --- Main execution block ---
if __name__ == '__main__':
    # Define input and output file paths
    input_file = 'filtered_enriched_minecraft_rag_data.csv'  # Output from previous filtering step
    output_file = 'final_train_data.csv'                     # Final dataset for training

    # Execute the filtering process
    filter_non_empty_queries(input_file, output_file)