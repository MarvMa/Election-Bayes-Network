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
        df_unemployment_rates = pd.read_csv(input_file)
        print(df_unemployment_rates.columns)
        # Check for the 'year' column
        if 'Year' not in df_unemployment_rates.columns:
            raise ValueError("The input data must include a 'Year' column.")

        # Downsample by selecting every 4th row, excluding the last, and resetting the index
        df_unemployment_rates_downsampled = (
            df_unemployment_rates[::4]
            .drop(df_unemployment_rates.index[-1])
            .reset_index(drop=True)
        )

        # Calculate the mean unemployment rate, excluding the 'year' column
        unemployment_rate = (
            df_unemployment_rates_downsampled.iloc[:, 1:]
            .astype(float)  # Ensure columns are numeric
            .mean(axis=1)  # Compute row-wise mean
            .round(1)  # Round to 1 decimal place
        )
        # Create a new DataFrame with 'year' and 'unemployment-rate'
        df_unemployment_rate = pd.DataFrame({
            'year': df_unemployment_rates_downsampled['Year'],
            'unemployment-rate': unemployment_rate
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

if __name__ == "__main__":
    # Define file paths using Pathlib
    input_file = Path("./data/raw/unemployment-raw/1976-2024-unemployment-rates-nationwide.csv")
    output_file = Path("./data/preprocessed/unemployment_rate_with_year.csv")

    # Run the function
    calculate_unemployment_rate_with_year(input_file, output_file)
