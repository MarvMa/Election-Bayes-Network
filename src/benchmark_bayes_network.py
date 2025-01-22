import pandas as pd

from bayes_network import benchmark_helper
from main import run_beta_distribution

ELECTION_SEATS_TOTAL = 538


def calculate_percentage(number, total):
    """
    Calculate the percentage of a number relative to a total.

    Parameters:
        number (float): The part or subset.
        total (float): The whole or total value.

    Returns:
        float: The percentage of the number relative to the total.
               Returns None if the total is zero to avoid division by zero.
    """
    if total == 0:
        return None  # Avoid division by zero
    return number / total


def evaluate_prediction_result(prediction_result):
    """
    Evaluate the prediction result to determine which party has the higher value.

    Parameters:
        prediction_result: The result of a Bayesian Network query for 'Party'.

    Returns:
        tuple: A tuple containing the higher value (float) and the corresponding party ('DEMOCRATS' or 'REPUBLICANS').
    """
    # Retrieve values for each party
    democrats_value = prediction_result.values[0]  # Value for Party(Democrats)
    republicans_value = prediction_result.values[1]  # Value for Party(Republicans)

    # Determine the higher value
    if democrats_value > republicans_value:
        return democrats_value, "DEMOCRAT"
    else:
        return republicans_value, "REPUBLICAN"


def process_combined_data(file_path):
    """
    Processes the combined data file year by year, performing operations on rows corresponding to each year,
    removing the row temporarily, running calculations, and reinserting the row back after processing.

    Parameters:
        file_path (str): Path to the CSV file containing combined data.

    Logic:
        - Iterates over years from 1952 to 2024 in steps of 4.
        - For each year:
            1. Loads the current state of the CSV file.
            2. Finds the row corresponding to the current year.
            3. Temporarily removes the row and saves the updated CSV.
            4. Extracts required values for processing (e.g., unemployment, GDP, electoral votes).
            5. Calculates the actual seat percentage and performs operations such as:
                a. Running Beta-Distribution.
                b. Running Bayesian inference with the row data.
            6. Compares the actual and predicted results to determine match status.
            7. Appends the results to the benchmark results list.
            8. Reinserts the processed row back into the CSV file.
        - At the end, saves all benchmark results to a new CSV file.

    Returns:
        None: Results are saved to './data/benchmark/benchmark_results_gdb_eu_debt.csv'.
    """
    benchmark_results = []

    for year in range(1952, 2025, 4):  # Iterate over years from 1952 to 2024
        # Load the current CSV state
        combined_data = pd.read_csv(file_path)
        # Find the row corresponding to the current year
        row_data = combined_data[combined_data['year'] == year]
        if row_data.empty:
            print(f"No data found for the year {year}. Skipping...")
            continue
        # Remove the current row from the DataFrame
        combined_data = combined_data[combined_data['year'] != year].reset_index(drop=True)
        # Save the updated DataFrame back to the CSV
        combined_data.to_csv(file_path, index=False)

        year = row_data['year'].values[0]
        ue_value = row_data['ue_over_4_years'].values[0]
        gdp_value = row_data['gdp_avg_over_4_years'].values[0]
        debt_value = row_data['debt_avg_over_4_years'].values[0]
        election_won_seats = row_data['electoralvotes'].values[0]
        party_simplified = row_data['party_simplified'].values[0]

        actual_seat_percentage = calculate_percentage(election_won_seats, ELECTION_SEATS_TOTAL)

        # Run Beta-Distribution
        run_beta_distribution()

        prediction_result = benchmark_helper(gdp_value, ue_value, debt_value)
        predicted_seat_percentage, predicted_winning_party = evaluate_prediction_result(prediction_result)

        match_status = "MATCHED" if party_simplified.upper() == predicted_winning_party else "DID NOT MATCH"

        # Append the benchmark result
        benchmark_results.append({
            "Year": year,
            "Actual Party": party_simplified,
            "Actual Seat Percentage": actual_seat_percentage,
            "Predicted Winning Party": predicted_winning_party,
            "Predicted Seat Percentage": predicted_seat_percentage,
            "Match Status": match_status
        })

        # Reinsert the row back into the file
        combined_data = pd.read_csv(file_path)
        combined_data = pd.concat([combined_data, row_data], ignore_index=True)
        combined_data.to_csv(file_path, index=False)

    benchmark_results_df = pd.DataFrame(benchmark_results)
    benchmark_results_df.sort_values(by="Year", inplace=True)
    benchmark_results_df.to_csv("./data/benchmark/benchmark_results.csv", index=False)

    print("Benchmark results saved to 'benchmark_results_gdb_eu_debt.csv'.")


# Example usage
if __name__ == "__main__":
    combined_file_path = "./data/preprocessed/combined.csv"

    process_combined_data(combined_file_path)
    print("Processing complete.")
