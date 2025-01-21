from pathlib import Path
from beta_distribution import calculate_and_visualize_distributions
from data_preparation.categorize_data import process_and_categorize_csv
from data_preparation.features.unemployment_rates import calculate_unemployment_rate_with_year, \
    calculate_mean_unemployment_rate_over_4_years
from data_preparation.utils.preprocessing import preprocessFeatureData
import pandas as pd

CATEGORIZED_OUTPUT_DIR = Path("./data/categorized_data")
BETA_DIST_OUTPUT_DIR = Path("./data/beta-distribution/plots")
ELECTION_RESULTS_FILE = Path("./data/preprocessed/1900-2024-historical-presidents.csv")


def main():
    # generate_unemployment_rate()
    # generate_gdp_rate()
    # process_unemployment_rates()
    generate_unemployment_rate_2()

def generate_unemployment_rate_2():
    
    raw_unemployment_file = Path("./data/raw/unemployment-raw/raw-unemployment-rates.csv")
    processed_unemployment_with_year = Path("./data/preprocessed/unemployment_rate_with_year.csv")
    processed_unemployment_mean_4_years = Path("./data/preprocessed/unemployment_rate_with_mean_over_4_years.csv")

    # print("Processing unemployment rates...")
    # calculate_unemployment_rate_with_year(raw_unemployment_file, processed_unemployment_with_year)
    # calculate_mean_unemployment_rate_over_4_years(raw_unemployment_file, processed_unemployment_mean_4_years)
    preprocessFeatureData(raw_unemployment_file, processed_unemployment_with_year, False)
    preprocessFeatureData(raw_unemployment_file, processed_unemployment_mean_4_years, True)
    
    # Step 2: Categorize data
    column_to_categorize = "avg_gdp_over_4_years"
    column_to_categorize_election_year = "annual_gdp"
    num_categories = 3

    # print("debug: ", processed_unemployment_with_year)
    # print("debug: ", pd.read_csv(processed_unemployment_mean_4_years).columns)



    categorized_unemployment_with_year_path = categorize_data(processed_unemployment_with_year,
                                                              column_to_categorize_election_year,
                                                              num_categories, CATEGORIZED_OUTPUT_DIR)
    categorized_unemployment_mean_4_years_path = categorize_data(processed_unemployment_mean_4_years,
                                                                 column_to_categorize, num_categories,
                                                                 CATEGORIZED_OUTPUT_DIR)

    # Step 3: Calculate and visualize beta distributions
    calculate_and_visualize_beta_distributions(processed_unemployment_with_year,
                                               categorized_unemployment_with_year_path, ELECTION_RESULTS_FILE,
                                               BETA_DIST_OUTPUT_DIR, column_to_categorize_election_year)
    calculate_and_visualize_beta_distributions(processed_unemployment_mean_4_years,
                                               categorized_unemployment_mean_4_years_path, ELECTION_RESULTS_FILE,
                                               BETA_DIST_OUTPUT_DIR, column_to_categorize)


def generate_unemployment_rate():
    # Step 1: Process unemployment rates
    processed_unemployment_with_year, processed_unemployment_mean_4_years = process_unemployment_rates()

    # Step 2: Categorize data
    column_to_categorize = "unemployment-rate"
    column_to_categorize_election_year = "unemployment-rate-election-year"
    num_categories = 3
    categorized_unemployment_with_year_path = categorize_data(processed_unemployment_with_year,
                                                              column_to_categorize_election_year,
                                                              num_categories, CATEGORIZED_OUTPUT_DIR)
    categorized_unemployment_mean_4_years_path = categorize_data(processed_unemployment_mean_4_years,
                                                                 column_to_categorize, num_categories,
                                                                 CATEGORIZED_OUTPUT_DIR)

    # Step 3: Calculate and visualize beta distributions
    calculate_and_visualize_beta_distributions(processed_unemployment_with_year,
                                               categorized_unemployment_with_year_path, ELECTION_RESULTS_FILE,
                                               BETA_DIST_OUTPUT_DIR, column_to_categorize_election_year)
    calculate_and_visualize_beta_distributions(processed_unemployment_mean_4_years,
                                               categorized_unemployment_mean_4_years_path, ELECTION_RESULTS_FILE,
                                               BETA_DIST_OUTPUT_DIR, column_to_categorize)
def generate_gdp_rate():

    processed_gdp_path_election_year = "./data/preprocessed/gdp_election_year.csv"
    processed_gdp_path = "./data/preprocessed/gdp_election_mean_over_4_years.csv"

    # Step 2: Categorize data
    column_to_categorize = "gdp"
    column_to_categorize_election_year = "gdp-election-year"
    num_categories = 3
    # categorized_gdp_with_year_path = categorize_data(processed_gdp_path_election_year,
    #                                                           column_to_categorize_election_year,
    #                                                           num_categories, CATEGORIZED_OUTPUT_DIR)
    categorized_gdp_mean_4_years_path = categorize_data(processed_gdp_path,
                                                                 column_to_categorize, num_categories,
                                                                 CATEGORIZED_OUTPUT_DIR)

    # # Step 3: Calculate and visualize beta distributions
    # calculate_and_visualize_beta_distributions(processed_gdp_path_election_year,
    #                                            categorized_gdp_with_year_path, ELECTION_RESULTS_FILE,
    #                                            BETA_DIST_OUTPUT_DIR, column_to_categorize_election_year)
    calculate_and_visualize_beta_distributions(processed_gdp_path,
                                               categorized_gdp_mean_4_years_path, ELECTION_RESULTS_FILE,
                                               BETA_DIST_OUTPUT_DIR, column_to_categorize)


def process_unemployment_rates():
    raw_unemployment_file = Path("./data/raw/unemployment-raw/raw-unemployment-rates.csv")
    processed_unemployment_with_year = Path("./data/preprocessed/unemployment_rate_with_year.csv")
    processed_unemployment_mean_4_years = Path("./data/preprocessed/unemployment_rate_with_mean_over_4_years.csv")

    # print("Processing unemployment rates...")
    # calculate_unemployment_rate_with_year(raw_unemployment_file, processed_unemployment_with_year)
    # calculate_mean_unemployment_rate_over_4_years(raw_unemployment_file, processed_unemployment_mean_4_years)
    preprocessFeatureData(raw_unemployment_file, processed_unemployment_with_year, False)
    preprocessFeatureData(raw_unemployment_file, processed_unemployment_mean_4_years, True)

    print(processed_unemployment_with_year)

    return processed_unemployment_with_year, processed_unemployment_mean_4_years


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
