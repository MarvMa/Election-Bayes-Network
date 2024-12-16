import pandas as pd
from pathlib import Path
import os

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

#TODO: Needs fix. mean is not being calculated over 4 year periods due to modulo calculation 
def calculate_mean_umenployment_rate_over_4_years(input_file: Path, output_file: Path):
    """
    Calculate unemployment rates and include the year column in the output, as well as 
    the average unemployment rate every 4 years.

    Args:
        input_file (Path): Path to the raw unemployment data CSV file.
        output_file (Path): Path to save the processed unemployment rate CSV file.

    Returns:
        None
    """
    try:
        # Load the dataset
        df_unemployment_rates = pd.read_csv(input_file, delimiter=";")
        print(df_unemployment_rates.columns)
        
        # Check if the 'Year' column exists
        if 'Year' not in df_unemployment_rates.columns:
            raise ValueError("The input data must include a 'Year' column.")
        
        # Calculate the annual average by averaging the columns excluding the 'Year' and 'Annual' columns
        df_unemployment_rates["Annual"] = df_unemployment_rates.iloc[:, 1:-1].mean(axis=1).round(2)
        
        # Group the data by every 4 years and calculate the average for each group
        df_unemployment_rates["Year_group"] = (df_unemployment_rates["Year"] // 4) * 4
        average_per_4_years = df_unemployment_rates.groupby("Year_group")["Annual"].mean()
        
        # Map the calculated 4-year average back to the DataFrame
        df_unemployment_rates["Average_per_4_years"] = df_unemployment_rates['Year_group'].map(average_per_4_years).round(2)
        
        # Drop the temporary 'Year_group' column
        df_unemployment_rates = df_unemployment_rates.drop(labels="Year_group", axis=1)

        # Ensure the output directory exists
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # Save the processed DataFrame to a CSV file
        df_unemployment_rates.to_csv(output_file, index=False)

        print(f"Unemployment rates with 4-year averages saved successfully to: {output_file}")
    
    except FileNotFoundError as e:
        print(f"Error: The file '{input_file}' was not found. Please check the path and try again.")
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

    # print(os.path.exists("data-preparation/features/ue-rates-processing.ipynb"))