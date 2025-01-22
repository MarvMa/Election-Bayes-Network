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
        df_unemployment_rates = pd.read_csv(input_file, delimiter=";")

        if 'Year' not in df_unemployment_rates.columns:
          raise ValueError("The input data must include a 'Year' column.")

        # Calculate the "annual" column as the mean of all the years (excluding the first and last columns)
        df_unemployment_rates["annual"] = df_unemployment_rates.iloc[:, 1:-1].mean(axis=1).round(2)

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
        # series_electoralvotes = pd.Series(pd.read_csv("data/preprocessed/1900-2024-historical-presidents.csv")["electoralvotes"])
        # print(series_electoralvotes)
        # df_unemployment_rate = pd.DataFrame({
        #     "year": df_unemployment_rates_downsampled["Year"],
        #     "unemployment-rate-election-year": df_unemployment_rates_downsampled["annual"],
        #     "electoralvotes": series_electoralvotes["electoralvotes"]
        # })

        # merge with winners dataframe for electoralvotes column:
        df_winners = pd.read_csv("data/preprocessed/1900-2024-historical-presidents.csv")
        df_unemployment_rate = pd.merge(df_winners, df_unemployment_rates_downsampled, left_on="year", right_on="Year", how="inner")
        df_unemployment_rate = df_unemployment_rate[["year", "party_simplified", "annual", "electoralvotes"]]

        output_file.parent.mkdir(parents=True, exist_ok=True)

        df_unemployment_rate.to_csv(output_file, index=False)

        print(f"Unemployment rates saved successfully to: {output_file}")

    except FileNotFoundError as e:
        print(f"Error: The file '{input_file}' was not found. Please check the path and try again.")
    except ValueError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

def calculate_mean_unemployment_rate_over_4_years(input_file:Path, output_file:Path):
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
        df = pd.read_csv(input_file, delimiter=";")
        # print(df_unemployment_rates.columns)
        if 'Year' not in df.columns:
          raise ValueError("The input data must include a 'Year' column.")

        df["annual"] = df.iloc[:, 1:-1].mean(axis=1).round(2)
        
        # Remove the year 1948, as it will not be considered in the 4-year group calculations
        df = df[df["Year"] > 1948]

        df["Year_group"] = (df["Year"] // 4) * 4
        df.loc[df["Year"] % 4 == 0, "Year_group"] -= 4  # Adjust the year group by subtracting 4 for election years
        
        average_per_4_years = df.groupby("Year_group")["annual"].mean()

        df["average_per_4_years"] = df["Year_group"].map(average_per_4_years)

        df["average_per_4_years"] = df["average_per_4_years"].round(2)

        df_election_years = df[df["Year"] % 4 == 0]
        df_election_years = df_election_years[(df_election_years["Year"] >= 1952) & (df_election_years["Year"] <= 2024)]

        # df_result = pd.DataFrame({
        #     "year": df_election_years["Year"],
        #     "unemployment-rate": df_election_years["average_per_4_years"], 
        # })

        df_winners = pd.read_csv("data/preprocessed/1900-2024-historical-presidents.csv")
        df_result = pd.merge(df_winners, df_election_years, left_on="year", right_on="Year", how="inner")
        df_result = df_result[["year", "party_simplified", "average_per_4_years", "electoralvotes"]]

        df_result.to_csv(output_file, index=False)

        print(f"File successfully saved to: {output_file}")

    except FileNotFoundError as e:
        print(f"Error: The file '{input_file}' was not found. Please check the path.")
    except ValueError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

