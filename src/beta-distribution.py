import numpy as np
import pandas as pd
import json
from pathlib import Path
from scipy.stats import beta

def fit_beta_distribution(category_data):
    """
    Fits a beta distribution to the given data.

    Args:
        category_data (list): List of numerical values in the category.

    Returns:
        dict: Alpha and beta parameters of the fitted distribution.
    """
    if len(category_data) < 2:
        raise ValueError("Not enough data points to fit a beta distribution.")

    # Normalize data to the range [0, 1]
    min_val, max_val = min(category_data), max(category_data)
    if min_val == max_val:
        raise ValueError("All data points have the same value, cannot fit beta distribution.")

    normalized_data = [(x - min_val) / (max_val - min_val) for x in category_data]

    # Validate normalized data
    if not all(0 < x < 1 for x in normalized_data):
        raise ValueError("Invalid data points after normalization for beta fitting.")

    # Fit beta distribution
    a, b, _, _ = beta.fit(normalized_data, floc=0, fscale=1)
    return {"alpha": a, "beta": b}

def process_election_results(election_results_path):
    """
    Processes election results to map years to winning parties.

    Args:
        election_results_path (str): Path to the election results CSV file.

    Returns:
        dict: Mapping of years to winning party.
    """
    df = pd.read_csv(election_results_path)
    return dict(zip(df['year'], df['party_simplified']))

def calculate_beta_distributions(feature_data_path, categorized_data_path, election_results_path, output_path):
    """
    Calculate beta distributions for each feature category and year, grouped by party.

    Args:
        feature_data_path (str): Path to the feature data CSV.
        categorized_data_path (str): Path to the categorized data JSON.
        election_results_path (str): Path to the election results CSV.
        output_path (str): Path to save the results JSON.

    Returns:
        None
    """
    # Load feature data
    feature_data = pd.read_csv(feature_data_path)

    # Load categorized data
    with open(categorized_data_path, 'r') as f:
        categorized_data = json.load(f)

    # Process election results
    year_to_party = process_election_results(election_results_path)

    # Initialize results
    party_beta_distributions = {"DEMOCRAT": {}, "REPUBLICAN": {}}

    # Iterate through categories
    for category, values in categorized_data['categorized_data'].items():
        if not values:
            print(f"Warning: No data points for category {category}. Skipping category.")
            continue

        category_years = feature_data['year'][:len(values)]  # Align years with values

        for year, value in zip(category_years, values):
            if year not in year_to_party:
                continue

            party = year_to_party[year]

            # Collect data for beta distribution by party and category
            if category not in party_beta_distributions[party]:
                party_beta_distributions[party][category] = []

            party_beta_distributions[party][category].append(value)

    # Fit beta distributions for each category and party
    final_distributions = {"DEMOCRAT": {}, "REPUBLICAN": {}}
    for party, categories in party_beta_distributions.items():
        for category, values in categories.items():
            try:
                final_distributions[party][category] = fit_beta_distribution(values)
            except ValueError as e:
                print(f"Warning: {e} for {party} in {category}. Skipping category.")

    # Save results
    with open(output_path, 'w') as f:
        json.dump(final_distributions, f, indent=4)

    print(f"Beta distributions saved to {output_path}")

if __name__ == "__main__":
    feature_data_path = "./data/preprocessed/unemployment_rate_with_year.csv"
    election_results_path = "./data/preprocessed/1976-2020-election-winners.csv"
    categorized_data_path = "./data/categorized_data/unemployment_rate_with_year_unemployment-rate_categories.json"
    output_path = "./data/beta-distribution/beta_distributions_by_party.json"

    try:
        calculate_beta_distributions(
            feature_data_path,
            categorized_data_path,
            election_results_path,
            output_path
        )
    except Exception as e:
        print(f"Error: {e}")
