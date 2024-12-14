import numpy as np
import pandas as pd
import json
import os
from pathlib import Path

def categorize_data(data, thresholds):
    """
    Categorizes data based on user-defined thresholds.

    Args:
        data (list or np.array): List of numerical values.
        thresholds (dict): Dictionary with category names as keys and range boundaries as values.
            Example: {"Low": (None, 5), "Medium": (5, 7), "High": (7, None)}

    Returns:
        dict: A dictionary with category names as keys and corresponding values as lists.
    """
    categorized_data = {category: [] for category in thresholds.keys()}

    for value in data:
        for category, (lower, upper) in thresholds.items():
            if (lower is None or value >= lower) and (upper is None or value < upper):
                categorized_data[category].append(value)
                break

    return categorized_data

def determine_thresholds(data, num_categories):
    """
    Determines thresholds for categorization based on the number of categories.

    Args:
        data (list or np.array): List of numerical values.
        num_categories (int): Number of desired categories.

    Returns:
        dict: A dictionary with category names as keys and range boundaries as values.
    """
    sorted_data = np.sort(data)
    quantiles = np.linspace(0, 1, num_categories + 1)
    thresholds = {
        f"Category {i + 1}": (sorted_data[int(len(sorted_data) * quantiles[i])] if i > 0 else None,
                              sorted_data[int(len(sorted_data) * quantiles[i + 1])] if i < num_categories - 1 else None)
        for i in range(num_categories)
    }
    return thresholds

def process_and_categorize_csv(file_path, column_name, num_categories, output_dir):
    """
    Processes a CSV file to categorize data and saves the results.

    Args:
        file_path (str): Path to the CSV file.
        column_name (str): Column name to be analyzed.
        num_categories (int): Number of desired categories.
        output_dir (Path): Directory where categorized data will be saved.

    Returns:
        None: The results are saved to a file.
    """
    # Load the CSV file
    df = pd.read_csv(file_path)

    # Select the column
    if column_name not in df.columns:
        raise ValueError(f"Column '{column_name}' not found in the CSV file.")

    data = df[column_name].dropna().values

    # Determine thresholds
    thresholds = determine_thresholds(data, num_categories)

    # Categorize data
    categorized_data = categorize_data(data, thresholds)

    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate output file path
    base_name = Path(file_path).stem
    output_file = output_dir / f"{base_name}_{column_name}_categories.json"

    # Save results
    results = {
        "thresholds": thresholds,
        "categorized_data": categorized_data
    }
    with open(output_file, "w") as f:
        json.dump(results, f, indent=4)

    print(f"Results saved in '{output_file}'.")

if __name__ == "__main__":
    # Path to the previously saved unemployment rate file
    input_file = Path("./data/preprocessed/unemployment_rate_with_year.csv")
    column_name = "unemployment-rate"  # Column name
    num_categories = 3  # Number of categories

    # Output directory for categorized data
    output_dir = Path("./data/categorized_data")

    # Process and categorize the CSV file
    try:
        process_and_categorize_csv(input_file, column_name, num_categories, output_dir)
    except Exception as e:
        print(f"Error: {e}")
