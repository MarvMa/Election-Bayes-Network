from pathlib import Path
import pandas as pd

def preprocess_feature_data(src_fpath: str, avg_over_4_years: bool = False):
    """
    Function to merge custom data/ feature sets (e.g. as statewide unemployment rates, gpd, etc.)
    with historical winners from us presidential elections. Merged datasets are stored locally
    at pass dest filepath. Prerequisite read files are .csv format.
    Sometimes we want to calculate average value over four year election periods.

    Prerequisite: csv delimiter = ";" and table contains a "year" column
    
    When adding custom data processing for a new feature add a new case here

    Params:
        src_fpath: source file path to custom csv file
        dest_fpath: destination file path to where the merged file needs to be stored at
        avg_over_4_years: expects bool value if average value will be caclulated
    Returns:
        None
    """

    winners_fpath = "data/preprocessed/1900-2024-historical-presidents.csv"

    try:
        df_feature = pd.read_csv(src_fpath, delimiter=";")
        df_winners = pd.read_csv(winners_fpath)

        if not any(col.lower() == 'year' for col in df_feature.columns):
            raise ValueError("The input data must include a \"Year\" or \"year\" column.")

        match src_fpath:

            case feature if feature.is_file() and "unemployment" in feature.name:
                df_feature["ue_annual"] = df_feature.iloc[:, 1: -1].mean(axis=1).round(2)

                if avg_over_4_years:
                    print(f"Start processing {src_fpath} with average over 4 year election period...")

                    df_feature["Year_group"] = (df_feature["Year"] // 4) * 4 + 4
                    df_feature.loc[df_feature["Year"] % 4 == 0, "Year_group"] -= 4    # Adjust the year group by subtracting 4 for election years
                    
                    avg_gdp_over_4_years = df_feature.groupby("Year_group")["ue_annual"].mean()

                    df_feature["ue_over_4_years"] = df_feature["Year_group"].map(avg_gdp_over_4_years).round(2)

                    df_election_years = df_feature[df_feature["Year"] % 4 == 0]
                    df_election_years = df_election_years[(df_election_years["Year"] >= 1952) & (df_election_years["Year"] <= 2024)]

                    df_result = pd.merge(df_winners, df_election_years, left_on="year", right_on="Year", how="inner")
                    df_result = df_result[["year", "party_simplified", "ue_over_4_years", "electoralvotes"]]
                    return df_result[["year", "ue_over_4_years"]] # exit case

                else:
                    print(f"Start processing {src_fpath} ...")
                    df_feature_downsampled =    df_feature[::4].reset_index(drop=True)
                    df_result = pd.merge(df_winners, df_feature_downsampled, left_on="year", right_on="Year", how="inner")
                    df_result = df_result[["year", "party_simplified", "ue_annual", "electoralvotes"]]
                    return df_result[["year", "ue_annual"]] # exit case

            
            case feature if feature.is_file() and "gdp" in feature.name:

                if avg_over_4_years:
                    print(f"Start processing {src_fpath} with average over 4 year election period...")

                    df_feature["Year_group"] = (df_feature["Year"] // 4) * 4 + 4
                    df_feature.loc[df_feature["Year"] % 4 == 0, "Year_group"] -= 4    # Adjust the year group by subtracting 4 for election years
                    
                    gdp_over_4_years = df_feature.groupby("Year_group")["gdp-change"].mean()
                    df_feature["gdp_avg_over_4_years"] = df_feature["Year_group"].map(gdp_over_4_years).round(2)

                    df_election_years = df_feature[df_feature["Year"] % 4 == 0]
                    df_election_years = df_election_years[(df_election_years["Year"] >= 1952) & (df_election_years["Year"] <= 2024)]

                    df_result = pd.merge(df_winners, df_feature, left_on="year", right_on="Year", how="inner")
                    df_result = df_result[["year", "party_simplified", "gdp_avg_over_4_years", "electoralvotes"]]
                    return df_result[["year", "gdp_avg_over_4_years"]]

                else:
                    print(f"Start processing {src_fpath} ...")
                    df_feature_downsampled = df_feature[::4].reset_index(drop=True)
                    df_result = pd.merge(df_winners, df_feature_downsampled, left_on="year", right_on="Year", how="inner")
                    df_result = df_result[["year", "party_simplified", "gdp-change", "electoralvotes"]]
                    return df_result[["year", "gdp-change"]]
                
            case feature if feature.is_file() and "debt" in feature.name:

                # reverse year order
                df_feature = df_feature.iloc[::-1]
                df_feature["debt_change"] = df_feature["debt_outstanding"].pct_change().round(4)
                
                if avg_over_4_years:
                    print(f"Start processing {src_fpath} with average over 4 year election period...")
                    df_feature["Year_group"] = (df_feature["year"] // 4) * 4 + 4
                    df_feature.loc[df_feature["year"] % 4 == 0, "Year_group"] -= 4

                    debt_over_4_years = df_feature.groupby("Year_group")["debt_change"].mean()
                    df_feature["debt_avg_over_4_years"] = df_feature["Year_group"].map(debt_over_4_years).round(4)

                    df_election_years = df_feature[df_feature["year"] % 4 == 0]
                    df_election_years = df_election_years[(df_election_years["year"] >= 1952) & (df_election_years["year"] <= 2024)]

                    df_result = pd.merge(df_winners, df_feature, left_on="year", right_on="year", how="inner")
                    df_result = df_result[["year", "party_simplified", "debt_avg_over_4_years", "electoralvotes"]]
                    return df_result[["year", "debt_avg_over_4_years"]]
                else:
                    print(f"Start processing {src_fpath} ...")
                    df_feature_downsampled = df_feature[::4].reset_index(drop=True)
                    df_result = pd.merge(df_winners, df_feature_downsampled, left_on="year", right_on="year", how="inner")
                    df_result = df_result[["year", "party_simplified", "debt_change", "electoralvotes"]]
                    return df_result[["year", "debt_change"]]


    except FileNotFoundError as e:
        print(f"Error: The file '{src_fpath}' was not found. Please check the path.")
    except ValueError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

def merge_data_frames():
    """
    Add description
    """
    file_list = [
        "data/raw/unemployment-raw/raw-unemployment-rates.csv",
        "data/raw/gdp/real_gdp_growth(1).csv",
        "data/raw/federal-debt/hist-debt-19470930-20240930.csv"
    ]
    dest_fpath = "data/preprocessed/combined.csv"

    print("Start reading preprocessed files into dataframes ... ")

    winners_fpath = "data/preprocessed/1900-2024-historical-presidents.csv"
    df_winners = pd.read_csv(winners_fpath).drop("candidate", axis=1)

    df_ue_annual = preprocess_feature_data(src_fpath=Path(file_list[0]), avg_over_4_years=False)
    df_ue_over_4_years = preprocess_feature_data(src_fpath=Path(file_list[0]), avg_over_4_years=True)
    df_gdp = preprocess_feature_data(src_fpath=Path(file_list[1]), avg_over_4_years=True)
    df_gdp_over_4_years = preprocess_feature_data(src_fpath=Path(file_list[1]), avg_over_4_years=False)
    df_debt = preprocess_feature_data(src_fpath=Path(file_list[2]), avg_over_4_years=False)
    df_debt_over_4_year = preprocess_feature_data(src_fpath=Path(file_list[2]), avg_over_4_years=True)

    dfs = [df_winners, df_ue_annual, df_ue_over_4_years, df_gdp, df_gdp_over_4_years, df_debt, df_debt_over_4_year]
    df_final = dfs[0]

    for df in dfs[1:]:
        df_final = pd.merge(df_final, df, on='year', how='inner')
    
    df_final.to_csv(dest_fpath, index=False)
    print(f"Successfully merged and saved files to: {dest_fpath}")
    return

if __name__ == "__main__":
        merge_data_frames()
