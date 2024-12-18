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
    Processes a CSV file to categorize data with their corresponding years and saves the results.

    Args:
        file_path (str): Path to the CSV file.
        column_name (str): Column name to be analyzed.
        num_categories (int): Number of desired categories.
        output_dir (Path): Directory where categorized data will be saved.

    Returns:
        None: The results are saved to a file.
    """
    # Define the year column explicitly
    year_column = "year"

    # Load the CSV file
    df = pd.read_csv(file_path)

    # Check if the columns exist
    if column_name not in df.columns or year_column not in df.columns:
        raise ValueError(f"Columns '{column_name}' or '{year_column}' not found in the CSV file.")

    # Extract and clean data
    data = df[[column_name, year_column]].dropna()
    values = data[column_name].values
    years = data[year_column].values

    # Determine thresholds
    thresholds = determine_thresholds(values, num_categories)

    # Prepare input for categorization
    categorized_input = [{"value": value, "year": int(year)} for value, year in zip(values, years)]

    # Categorize data
    categorized_data = {category: [] for category in thresholds.keys()}
    for item in categorized_input:
        for category, (lower, upper) in thresholds.items():
            if (lower is None or item["value"] >= lower) and (upper is None or item["value"] < upper):
                categorized_data[category].append(item)
                break

    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate output file path
    base_name = Path(file_path).stem
    output_file = output_dir / f"{base_name}_{column_name}_categories_with_year.json"

    # Save results
    results = {
        "thresholds": thresholds,
        "categorized_data": categorized_data
    }
    with open(output_file, "w") as f:
        json.dump(results, f, indent=4)

    print(f"Results saved in '{output_file}'.")

    return "." / output_file
