import pandas as pd
from pathlib import Path

def calculate_unemployment_rate_with_year(input_file, output_file):
    """
    Calculate unemployment rates and include the year column in the output.

    Args:
        input_file (Path): Path to the raw unemployment data CSV file.
        output_file (Path): Path to save the processed unemployment rate CSV file.

    Returns:
        None
    """
    try:
        # Load the dataset
        # Read the data from the CSV file
        df_unemployment_rates = pd.read_csv(input_file, delimiter=";")
        # print(df_unemployment_rates.columns)
        # Check for the 'year' column
        if 'Year' not in df_unemployment_rates.columns:
          raise ValueError("The input data must include a 'Year' column.")

        # Calculate the 'Annual' column as the mean of all the years (excluding the first and last columns)
        df_unemployment_rates["Annual"] = df_unemployment_rates.iloc[:, 1:-1].mean(axis=1).round(2)

        # Downsample by selecting every 4th row, excluding the last, and resetting the index
        df_unemployment_rates_downsampled = (
            df_unemployment_rates[::4]
            # .drop(df_unemployment_rates.index[-1])
            .reset_index(drop=True)
        )

        # Calculate the mean unemployment rate, excluding the 'year' column
        # unemployment_rate = (
        #     df_unemployment_rates_downsampled.iloc[:, 1:]
        #     .astype(float)  # Ensure columns are numeric
        #     .mean(axis=1)  # Compute row-wise mean
        #     .round(1)  # Round to 1 decimal place
        # )
        # Create a new DataFrame with 'year' and 'unemployment-rate'
        df_unemployment_rate = pd.DataFrame({
            'year': df_unemployment_rates_downsampled['Year'],
            'unemployment-rate': df_unemployment_rates_downsampled["Annual"]
        })

        # Ensure output directory exists
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # Save the DataFrame to a CSV file
        df_unemployment_rate.to_csv(output_file, index=False)

        print(f"Unemployment rates saved successfully to: {output_file}")

    except FileNotFoundError as e:
        print(f"Error: The file '{input_file}' was not found. Please check the path and try again.")
    except ValueError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

def calculate_mean_umenployment_rate_over_4_years(input_file, output_file):
    """
    Calculates the average unemployment rate for each 4-year group, where for election years
    (e.g., 1952, 1956), the average of the years from 1949-1952 or 1953-1956 is used.
    Only election years from 1952 to 2024 will be written to the output CSV.

    Args:
        input_file (str): Path to the input CSV file.
        output_file (str): Path to save the output CSV file.

    Returns:
        None
    """
    try:
        # Read the data from the CSV file
        df = pd.read_csv(input_file, delimiter=";")
        # print(df_unemployment_rates.columns)
        # Check for the 'year' column
        if 'Year' not in df.columns:
          raise ValueError("The input data must include a 'Year' column.")

        # Calculate the 'Annual' column as the mean of all the years (excluding the first and last columns)
        df["Annual"] = df.iloc[:, 1:-1].mean(axis=1).round(2)
        
        # Remove the year 1948, as it will not be considered in the 4-year group calculations
        df = df[df["Year"] > 1948]

        # Group years into 4-year intervals, with election years (e.g., 1952, 1956) using the last 4 years
        df["Year_group"] = (df["Year"] // 4) * 4
        df.loc[df["Year"] % 4 == 0, "Year_group"] -= 4  # Adjust the year group by subtracting 4 for election years
        
        # Calculate the average unemployment rate for each 4-year group
        average_per_4_years = df.groupby("Year_group")["Annual"].mean()

        # Assign the calculated average to the corresponding 4-year group
        df["Average_per_4_years"] = df["Year_group"].map(average_per_4_years)

        # Round the 'Average_per_4_years' column to 2 decimal places
        df["Average_per_4_years"] = df["Average_per_4_years"].round(2)

        # Filter the DataFrame to only include election years from 1952 to 2024
        df_election_years = df[df["Year"] % 4 == 0]
        df_election_years = df_election_years[(df_election_years["Year"] >= 1952) & (df_election_years["Year"] <= 2024)]

        # Create a new DataFrame with 'year' and 'unemployment-rate'
        df_result = pd.DataFrame({
            'year': df_election_years['Year'],
            'mean-unemployment-rate-over-4-years': df_election_years["Average_per_4_years"]
        })

        # Save the result to the output CSV file
        df_result.to_csv(output_file, index=False)

        print(f"File successfully saved to: {output_file}")

    except FileNotFoundError as e:
        print(f"Error: The file '{input_file}' was not found. Please check the path.")
    except ValueError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    # Define file paths using Pathlib
    input_file = Path("./data/raw/unemployment-raw/1948-2024-unemployment-rates-nationwide.csv")
    output_file = Path("./data/preprocessed/unemployment_rate_with_year.csv")

    # Run the function
    calculate_unemployment_rate_with_year(input_file, output_file)

    input_file = Path("./data/raw/unemployment-raw/1948-2024-unemployment-rates-nationwide.csv")
    output_file = Path("./data/preprocessed/unemployment_rate_with_mean_over_4_years.csv")

    calculate_mean_umenployment_rate_over_4_years(input_file, output_file)

