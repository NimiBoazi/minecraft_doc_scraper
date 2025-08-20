import os
import json
import csv
import time
"""
Query Generation for Minecraft Modding RAG Dataset

This script uses LLMs to generate synthetic queries that pair with Minecraft modding
documentation chunks. It creates task-oriented queries of varying specificity levels
(high/mid/low) to simulate real user information needs and builds a comprehensive
CSV dataset for retrieval-augmented generation systems.

The query generation follows a detailed system prompt to ensure diversity, 
relevance, and realism of the generated tasks while maintaining consistency
with Minecraft modding conventions.
"""

from typing import Dict, Any, Optional, List, Literal
from openai import OpenAI
from pydantic import BaseModel, Field, conlist, constr

# Initialize OpenAI client with API key from env
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# -----------------------------
# System Prompt for Query Generation
# -----------------------------
SYSTEM = """You are an experienced Minecraft mod creator and RAG data author.
Your job is to generate EXACTLY four short, mission-oriented TASKS (not questions) that pair well with the provided documentation for a task+data RAG system.

Task levels:
- HIGH = generic conceptual modding goals (feature-level).
- MID  = less generic, technically specific steps or API patterns (loader/version-aware when obvious).
- LOW  = very specific code/config details (e.g., constructor params, JSON keys, exact registration calls).

Decide the split of task levels based on the documentation:
- If a substantial part of the doc is code examples or other actionable anchors (non-trivial code blocks, API/class names, method/ctor signatures, JSON/TOML schemas, Gradle/mappings, or precise file paths) → emit: 1 HIGH, 3 MID.
- Otherwise (mostly conceptual prose) → emit: 4 HIGH.

Subject coverage:
- Identify the four most substantial ideas/topics in the doc.
- Map each task to a subject so the four tasks span all subjects; if fewer than four subjects exist, reuse a subject but vary the angle/phrasing so tasks remain clearly distinct.

Constraints for each task:
- Imperative voice; single line; no quotes; no question marks.
- Tasks must be distinct after lowercasing and collapsing whitespace.
- Use prior Minecraft modding knowledge for realism and helpfulness.
- IMPORTANT- If the doc names a specific example object (e.g., a particular block/item), do NOT reuse that exact name. You may include at most TWO invented examples across the four tasks, and they must be different from each other.
- IMPORTANT - Do not generate LOW level tasks!

Output policy:
- Do not explain your reasoning.
- Output only the four structured tasks with their level as required by the calling schema.
"""


def build_user_prompt(content: str) -> str:
    """
    Constructs the user prompt for query generation.
    
    Args:
        content (str): The documentation content to generate queries for
        
    Returns:
        str: Formatted user prompt including the documentation
    """
    return (
        "From the documentation below, produce EXACTLY four mission-oriented TASKS (not questions) "
        "for a Minecraft modding RAG dataset, following the system rules. "
        "Output only the four structured tasks with their level.\n\n"
        "Documentation:\n"
        f"---\n{content}\n---"
    )

# -----------------------------
# Structured Output schema
# -----------------------------
class QueryItem(BaseModel):
    """Individual query with its difficulty level."""
    level: Literal["high", "mid", "low"]
    task: str = Field()

class FourTasks(BaseModel):
    """Container for exactly four task queries."""
    # Exactly four tasks: [{"level": "...", "task": "..."} x4]
    queries: List[QueryItem] = Field(min_length=4, max_length=4)

# -----------------------------
# Model call
# -----------------------------
def generate_four_queries(
    content: str,
    model: str = "gpt-4.1",  # or "gpt-5-mini" if that's what you use
    max_output_tokens: int = 600,
    seed: Optional[int] = None,
) -> Optional[Dict[str, Any]]:
    """
    Generates four task queries for a content chunk using LLM.
    
    This function calls the OpenAI API with structured output format to generate
    four task-oriented queries at appropriate difficulty levels based on the
    content of a documentation chunk.
    
    Args:
        content (str): Documentation content to generate queries for
        model (str): The LLM model to use for generation
        max_output_tokens (int): Maximum number of output tokens to generate
        seed (Optional[int]): Random seed for reproducible generation
        
    Returns:
        Optional[Dict[str, Any]]: Dictionary with generated queries, or None on failure
    """
    try:
        response = client.responses.parse(
            model=model,
            input=[
                {"role": "system", "content": SYSTEM},
                {"role": "user",   "content": build_user_prompt(content)},
            ],
            text_format=FourTasks,          # Pydantic schema → structured output
            max_output_tokens=max_output_tokens,
            # NOTE: Do not pass temperature/top_p for GPT-5 unless docs explicitly allow it
            **({"seed": seed} if seed is not None else {}),
        )

        # Handle refusals/incomplete (Structured Outputs helper sets .output_parsed on success)
        parsed = response.output_parsed
        if parsed is None:
            # Optional: inspect response.status / response.output for debugging
            return None

        return parsed.model_dump()

    except Exception as e:
        # Log and allow caller to decide how to handle missing results
        print(f"OpenAI error: {e}")
        return None

def find_first_metadata_keys(root_dir):
    """
    Discover metadata keys from the first valid JSON object in the dataset.
    
    This function scans the directory structure to find the first valid JSON file
    containing an array of data chunks, extracts the metadata keys from the first
    chunk, and returns them as a sorted list to use as CSV headers.
    
    Args:
        root_dir (str): Root directory to search for JSON files
        
    Returns:
        list: Sorted list of metadata keys, or empty list if none found
    """
    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith('.json'):
                file_path = os.path.join(dirpath, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if isinstance(data, list) and data:
                            first_item = data[0]
                            if isinstance(first_item, dict) and 'metadata' in first_item:
                                return sorted(first_item['metadata'].keys())
                except (json.JSONDecodeError, IndexError):
                    continue
    
    # If no valid metadata found
    return []

def process_data_to_csv(root_dir: str, output_csv_path: str):
    """
    Processes JSON files, generates 4 queries per object via OpenAI, includes
    the query level (High, Mid, Low), and writes each as a row in a CSV file.
    """
    abs_root_dir = os.path.abspath(root_dir)
    if not os.path.isdir(abs_root_dir):
        print(f"Error: Root directory does not exist: {abs_root_dir}")
        return

    print("Determining CSV headers from data...")
    metadata_headers = find_first_metadata_keys(abs_root_dir)
    if not metadata_headers:
        print("Error: Could not find any valid metadata in the JSON files to create CSV headers.")
        return
        
    csv_headers = ['object_id', 'level', 'query', 'content'] + metadata_headers
    print(f"CSV Headers will be: {csv_headers}")

    object_id_counter = 1
    rows_written_counter = 0

    try:
        with open(output_csv_path, 'w', newline='', encoding='utf-8') as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=csv_headers)
            writer.writeheader()

            print(f"\nStarting recursive scan in: {abs_root_dir}")
            for dirpath, _, filenames in os.walk(abs_root_dir):
                for filename in filenames:
                    if filename.endswith('.json'):
                        file_path = os.path.join(dirpath, filename)
                        print(f"\nProcessing file: {file_path}")
                        
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                data = json.load(f)
                                if not isinstance(data, list):
                                    continue
                                
                                for item in data:
                                    content = item.get('content')
                                    metadata = item.get('metadata')
                                    
                                    if not content or not isinstance(metadata, dict):
                                        continue

                                    print(f"  -> Generating 4 queries for object ID: {object_id_counter}...")
                                    generation_result = generate_four_queries(content)
                                    
                                    # Create the base row data, shared by all queries for this object
                                    base_row_data = {
                                        'object_id': object_id_counter,
                                        'content': content
                                    }
                                    for key in metadata_headers:
                                        value = metadata.get(key, '')
                                        # Handle list values by joining them into a string
                                        base_row_data[key] = ', '.join(map(str, value)) if isinstance(value, list) else value
                                    
                                    # Check if the API call was successful and returned the expected format
                                    if generation_result and "queries" in generation_result and isinstance(generation_result["queries"], list):
                                        queries = generation_result["queries"]
                                        print(f"  -> Success! Writing {len(queries)} rows.")
                                        for query_obj in queries:
                                            row = base_row_data.copy()
                                            row['level'] = query_obj.get('level', '')
                                            row['query'] = query_obj.get('task', '')
                                            writer.writerow(row)
                                            rows_written_counter += 1
                                    else:
                                        # On failure, write one fallback row with empty query/level
                                        print(f"  -> API error or invalid format for object ID {object_id_counter}. Writing single fallback row.")
                                        row = base_row_data.copy()
                                        row['level'] = ''
                                        row['query'] = ''
                                        writer.writerow(row)
                                        rows_written_counter += 1

                                    object_id_counter += 1
                                    time.sleep(1.5) # Rate limit to avoid overwhelming the API

                        except (json.JSONDecodeError, TypeError) as e:
                            print(f"Warning: Could not process file {file_path}. Error: {e}")

    except Exception as e:
        print(f"\nAn unexpected error occurred during CSV writing: {e}")

    print("\n--------------------")
    print("Processing Complete.")
    print(f"Total source objects processed: {object_id_counter - 1}")
    print(f"Total rows written to CSV: {rows_written_counter}")
    print(f"Output saved to: {output_csv_path}")
    print("--------------------")

if __name__ == '__main__':
    # --- Configuration ---
    # IMPORTANT: Update this path to your actual data directory
    root_data_directory = 'clean_split_merge_json_data'
    output_csv_file = 'enriched_minecraft_rag_data.csv'

    # --- Execution ---
    if os.path.isdir(root_data_directory):
        process_data_to_csv(root_data_directory, output_csv_file)
    else:
        print("Please update the 'root_data_directory' variable in the script to point to your main data folder.")
        print(f"Current invalid path: '{root_data_directory}'")