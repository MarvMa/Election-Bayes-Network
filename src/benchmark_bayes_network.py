
# TODO:
# - Löschen eines Datensatzes aus combined_data
# - Diesen Datensatz als test-daten verwenden
# - Beta Verteilung erneut durchführen
# - Aus Test-Datensatz Feature daten in bayes-inference einfügen
# - Prozentuale verteilung der Gewonnenen Sitze berechnen und mit Wahrscheinlichkeits prediction abgleichen


import pandas as pd
from main import generate_gdp_rate, generate_unemployment_rate, generate_dept_rate


def categorize_test_data(testset):
    """
    Categorize the test data into the categories.
    """
    return 

def main():
    # List of valid election years
    valid_years = list(range(1952, 2025, 4))  # Election years occur every 4 years
    df_combined = pd.read_csv("../data/preprocessed/combined.csv")

    # Greet the user
    print("Welcome to the Baysian Network for the Presidential Election!")
    print("Please enter a year between 1952 and 2024.")
    print("The chosen election will be used as test datapoint for the Bayesian Network.")
    print(f"You can choose from the following years: {valid_years}")

    while True:
        try:
            user_input = input("Enter an election year: ")
            year = int(user_input)

            if year in valid_years:
                print(f"The election in {year} will be chosen as test datapoint.")

                # split datasets 
                trainset = df_combined[df_combined["year"] != year]
                testset = df_combined[df_combined["year"] == year]

                # run beta distribution
                generate_gdp_rate(trainset)
                generate_unemployment_rate(trainset)
                generate_dept_rate(trainset)

                # extract feature data into categories
                print(testset)
                categorize_test_data(testset)

                break
            else:
                print(f"{year} is not a valid presidential election year. Try again.")
        except ValueError:
            print("Invalid input. Please enter a number.")

if __name__ == "__main__":
    main()
