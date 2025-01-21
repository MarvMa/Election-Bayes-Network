from pathlib import Path
import pandas as pd

def preprocessFeatureData(src_fpath: str, avg_over_4_years: bool = False):
  """
  Function to merge custom data/ feature sets (e.g. as statewide unemployment rates, gpd, etc.)
  with historical winners from us presidential elections. Merged datasets are stored locally
  at pass dest filepath. Prerequisite read files are .csv format.
  Sometimes we want to calculate average value over four year election periods.
  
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
        print(f"Start processing {src_fpath} ...")
        df_feature["ue_annual"] = df_feature.iloc[:, 1: -1].mean(axis=1).round(2)

        if(avg_over_4_years):
          print("avg_over_4_years flag is set to True. Start calculating annual average over whole election period of 4 years ...")

          df_feature["Year_group"] = (df_feature["Year"] // 4) * 4 + 4
          df_feature.loc[df_feature["Year"] % 4 == 0, "Year_group"] -= 4  # Adjust the year group by subtracting 4 for election years
          
          avg_gdp_over_4_years = df_feature.groupby("Year_group")["ue_annual"].mean()

          df_feature["ue_over_4_years"] = df_feature["Year_group"].map(avg_gdp_over_4_years).round(2)

                    df_election_years = df_feature[df_feature["Year"] % 4 == 0]
                    df_election_years = df_election_years[
                        (df_election_years["Year"] >= 1952) & (df_election_years["Year"] <= 2024)]

          df_result = pd.merge(df_winners, df_election_years, left_on="year", right_on="Year", how="inner")
          df_result = df_result[["year", "party_simplified", "ue_over_4_years", "electoralvotes"]]
          return df_result[["year", "ue_over_4_years"]] # exit case

        else:
          df_feature_downsampled =  df_feature[::4].reset_index(drop=True)
          df_result = pd.merge(df_winners, df_feature_downsampled, left_on="year", right_on="Year", how="inner")
          df_result = df_result[["year", "party_simplified", "ue_annual", "electoralvotes"]]
          return df_result[["year", "ue_annual"]] # exit case

      
      case feature if feature.is_file() and "gdp" in feature.name:
        print(f"start processing {src_fpath} ...")

        if(avg_over_4_years):
          print("avg_over_4_years flag is set to True. Start calculating annual average over whole election period of 4 years ...")

          df_feature["Year_group"] = (df_feature["Year"] // 4) * 4 + 4
          df_feature.loc[df_feature["Year"] % 4 == 0, "Year_group"] -= 4  # Adjust the year group by subtracting 4 for election years
          
          gdp_over_4_years = df_feature.groupby("Year_group")["gdp-change"].mean()
          df_feature["gdp_avg_over_4_years"] = df_feature["Year_group"].map(gdp_over_4_years).round(2)

          df_election_years = df_feature[df_feature["Year"] % 4 == 0]
          df_election_years = df_election_years[(df_election_years["Year"] >= 1952) & (df_election_years["Year"] <= 2024)]

          df_result = pd.merge(df_winners, df_feature, left_on="year", right_on="Year", how="inner")
          df_result = df_result[["year", "party_simplified", "gdp_avg_over_4_years", "electoralvotes"]]
          return df_result[["year", "gdp_avg_over_4_years"]]

        else:
          df_feature_downsampled = df_feature[::4].reset_index(drop=True)
          df_result = pd.merge(df_winners, df_feature_downsampled, left_on="year", right_on="Year", how="inner")
          df_result = df_result[["year", "party_simplified", "gdp-change", "electoralvotes"]]
          return df_result[["year", "gdp-change"]]

  except FileNotFoundError as e:
      print(f"Error: The file '{src_fpath}' was not found. Please check the path.")
  except ValueError as e:
      print(f"Error: {e}")
  except Exception as e:
      print(f"An unexpected error occurred: {e}")

def main():

  df_ue_annual = preprocessFeatureData(
    src_fpath=Path("data/raw/unemployment-raw/raw-unemployment-rates.csv"),
    avg_over_4_years=False)
  
  df_ue_over_4_years = preprocessFeatureData(
    src_fpath=Path("data/raw/unemployment-raw/raw-unemployment-rates.csv"), 
    avg_over_4_years=True)
  
  df_gdp = preprocessFeatureData(
     src_fpath=Path("data/raw/gdp/real_gdp_growth(1).CSV"),
     avg_over_4_years=True)

  df_gdp_over_4_years= preprocessFeatureData(
     src_fpath=Path("data/raw/gdp/real_gdp_growth(1).CSV"),
     avg_over_4_years=False)
  
  winners_fpath = "data/preprocessed/1900-2024-historical-presidents.csv"
  df_winners = pd.read_csv(winners_fpath).drop("candidate", axis=1)
  df_final = pd.merge(df_winners, df_ue_annual, how="inner", on="year")
  df_final = pd.merge(df_final, df_ue_over_4_years, how="left", on="year")
  df_final = pd.merge(df_final, df_gdp, how="inner", on="year")
  df_final = pd.merge(df_final, df_gdp_over_4_years, how="inner", on="year")
  # df_final = df_final.dropna()
  df_final.to_csv("data/preprocessed/combined.csv", index=False)



if __name__ == "__main__":
    main()
