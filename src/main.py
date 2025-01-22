from pathlib import Path

import pandas as pd

from beta_distribution import calculate_and_visualize_distributions
from data_preparation.categorize_data import process_and_categorize_csv
from data_preparation.utils.preprocessing import preprocess_feature_data

CATEGORIZED_OUTPUT_DIR = Path("./data/categorized_data")
BETA_DIST_OUTPUT_DIR = Path("./data/beta-distribution/plots")
ELECTION_RESULTS_FILE = Path("./data/preprocessed/1900-2024-historical-presidents.csv")
RAW_UNEMPLOYMENT_RATE = Path("./data/raw/unemployment-raw/raw-unemployment-rates.csv")
COMBINED_DATA = Path("./data/preprocessed/combined.csv")
NUM_CATEGORIES = 3

#TODO: make this code exportable 

def main():
    combined_data = pd.read_csv(COMBINED_DATA)

    generate_unemployment_rate(combined_data)
    generate_gdp_rate(combined_data)
    # generate_unemployment_rate_2()


def generate_unemployment_rate(combined_data: pd.DataFrame):
    column_to_categorize = "ue_over_4_years"
    column_to_categorize_election_year = "ue_annual"
    num_categories = 3
    categorized_unemployment_with_year_path = categorize_data(
        combined_data, column_to_categorize_election_year,
        num_categories, CATEGORIZED_OUTPUT_DIR)
    categorized_unemployment_mean_4_years_path = categorize_data(combined_data,
                                                                 column_to_categorize, num_categories,
                                                                 CATEGORIZED_OUTPUT_DIR)

    # Step 3: Calculate and visualize beta distributions
    calculate_and_visualize_beta_distributions(combined_data,
                                               categorized_unemployment_with_year_path, ELECTION_RESULTS_FILE,
                                               BETA_DIST_OUTPUT_DIR, column_to_categorize_election_year)
    calculate_and_visualize_beta_distributions(combined_data,
                                               categorized_unemployment_mean_4_years_path, ELECTION_RESULTS_FILE,
                                               BETA_DIST_OUTPUT_DIR, column_to_categorize)


def generate_gdp_rate(combined_data: pd.DataFrame):
    column_to_categorize = "gdp_avg_over_4_years"
    # categorized_gdp_with_year_path = categorize_data(processed_gdp_path_election_year,
    #                                                           column_to_categorize_election_year,
    #                                                           num_categories, CATEGORIZED_OUTPUT_DIR)
    categorized_gdp_mean_4_years_path = categorize_data(combined_data,
                                                        column_to_categorize, NUM_CATEGORIES,
                                                        CATEGORIZED_OUTPUT_DIR)

    # # Step 3: Calculate and visualize beta distributions
    # calculate_and_visualize_beta_distributions(processed_gdp_path_election_year,
    #                                            categorized_gdp_with_year_path, ELECTION_RESULTS_FILE,
    #                                            BETA_DIST_OUTPUT_DIR, column_to_categorize_election_year)
    calculate_and_visualize_beta_distributions(combined_data,
                                               categorized_gdp_mean_4_years_path, ELECTION_RESULTS_FILE,
                                               BETA_DIST_OUTPUT_DIR, column_to_categorize)


def categorize_data(input_file, column_to_categorize, num_categories, output_dir):
    print(f"Categorizing {column_to_categorize} rate data...")
    return process_and_categorize_csv(input_file, column_to_categorize, num_categories, output_dir)


def calculate_and_visualize_beta_distributions(unemployment_file, categorized_data_path, election_file, output_dir,
                                               column_to_categorize):
    print("Calculating and visualizing beta distributions...")
    calculate_and_visualize_distributions(unemployment_file, categorized_data_path, election_file, output_dir,
                                          column_to_categorize)


if __name__ == "__main__":
    main()
