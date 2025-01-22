import json
from itertools import product
from pathlib import Path

import pandas as pd
from pandas import DataFrame
from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination
from pgmpy.models import BayesianNetwork

from beta_distribution import get_threshold_range

PROBABILITY_DEMOCRATS = 'P(Democrats)'
PROBABILITY_REPUBLICANS = 'P(Republicans)'
GDP_FILE_PATH_CATEGORIES = "./data/categorized_data/gdp_avg_over_4_years_categories_with_year.json"
UE_FILE_PATH_CATEGORIES = "./data/categorized_data/ue_over_4_years_categories_with_year.json"
DEBT_FILE_PATH_CATEGORIES = "./data/categorized_data/debt_avg_over_4_years_categories_with_year.json"


def calculate_probabilities(data: DataFrame, name: str) -> DataFrame:
    probabilities = []
    for category, values in data.items():
        alpha = values['alpha']
        beta = values['beta']
        total = alpha + beta
        probabilities.append({
            f'{name}': category,
            PROBABILITY_DEMOCRATS: alpha / total,
            PROBABILITY_REPUBLICANS: beta / total
        })
    return pd.DataFrame(probabilities)


def validate_structure(dataframes, category_columns, probability_columns):
    if len(dataframes) < 2:
        raise ValueError("At least two DataFrames are required to combine probabilities.")

    for df, category_col in zip(dataframes, category_columns):
        if category_col not in df.columns:
            raise ValueError(f"The category column '{category_col}' is missing in one of the DataFrames.")
    if not all(col in df.columns for col in probability_columns):
        raise ValueError("All DataFrames must contain the specified probability columns.")


def combine_probabilities(dataframes, category_columns, probability_columns):
    """
    Combines multiple probability tables by calculating the average probabilities for each combination of categories.

    Parameters:
        dataframes (list of pd.DataFrame): List of DataFrames containing probability tables.
        category_columns (list of str): List of column names representing categories in the DataFrames.
        probability_columns (list of str): List of column names representing probabilities in the DataFrames.

    Returns:
        pd.DataFrame: Combined DataFrame with averaged probabilities for each category combination.
    """

    validate_structure(dataframes, category_columns, probability_columns)

    category_combinations = product(
        *[df[[category_col]].drop_duplicates().to_dict('records') for df, category_col in
          zip(dataframes, category_columns)]
    )

    combined_data = []

    # Calculate averaged probabilities for each combination
    for combination in category_combinations:
        merged_categories = {key: value for d in combination for key, value in d.items()}

        matching_probabilities = []
        for df, categories in zip(dataframes, combination):
            match = df
            for col, value in categories.items():
                match = match[match[col] == value]

            if not match.empty:
                matching_probabilities.append(match.iloc[0])

        if len(matching_probabilities) == len(dataframes):
            averaged_probabilities = {
                prob_col: sum(row[prob_col] for row in matching_probabilities) / len(dataframes)
                for prob_col in probability_columns
            }

            combined_data.append({**merged_categories, **averaged_probabilities})

    return pd.DataFrame(combined_data)


def create_bayes_network(feature_data):
    """
    Create a Bayesian Network using multiple feature data tables.

    Parameters:
        feature_data (dict): A dictionary where keys are feature names (e.g., 'GDP', 'UE') and values are
                             DataFrames containing categories and probabilities for each feature.

    Returns:
        BayesianNetwork: Trained Bayesian Network.
        VariableElimination: Inference engine for the Bayesian Network.
    """
    # Initialize Bayesian Network structure
    edges = [(feature, 'Party') for feature in feature_data.keys()]
    model = BayesianNetwork(edges)

    # Create CPDs for each feature
    cpd_list = []
    state_names = {}
    for feature, data in feature_data.items():
        state_names[feature] = data[feature].tolist()
        cpd = TabularCPD(
            variable=feature, variable_card=len(data[feature]),
            values=[[1 / len(data)] for _ in range(len(data))],  # Assign uniform probabilities
            state_names={feature: data[feature].tolist()}
        )
        cpd_list.append(cpd)

    # Create CPD for Party based on all features
    feature_keys = list(feature_data.keys())
    evidence_card = [len(data) for data in feature_data.values()]

    party_values = []
    for rows in product(*[data.iterrows() for data in feature_data.values()]):
        avg_democrats = sum(row[1]['P(Democrats)'] for row in rows) / len(feature_data)
        avg_republicans = sum(row[1]['P(Republicans)'] for row in rows) / len(feature_data)
        party_values.append([avg_democrats, avg_republicans])

    cpd_party = TabularCPD(
        variable='Party', variable_card=2,
        values=list(map(list, zip(*party_values))),  # Transpose the probabilities
        evidence=feature_keys,
        evidence_card=evidence_card,
        state_names={**state_names, 'Party': ['Democrats', 'Republicans']}
    )

    # Add CPDs to the model
    for cpd in cpd_list:
        model.add_cpds(cpd)
    model.add_cpds(cpd_party)

    # Check model consistency
    assert model.check_model()

    # Create inference engine
    inference = VariableElimination(model)

    return model, inference


def create_combined_probabilities():
    # given file path for values gdp avg over 4 years in json
    gdp_avg_over_4_years_path = Path("./data/beta-distribution/plots/data/values_gdp_avg_over_4_years.json")
    ue_avg_over_4_years_path = Path("./data/beta-distribution/plots/data/values_ue_over_4_years.json")
    debt_avg_over_4_years_path = Path("./data/beta-distribution/plots/data/values_debt_avg_over_4_years.json")

    gdp_data = pd.read_json(gdp_avg_over_4_years_path)
    ue_data = pd.read_json(ue_avg_over_4_years_path)
    debt_data = pd.read_json(debt_avg_over_4_years_path)

    gdp_probabilities = calculate_probabilities(gdp_data, "GDP")
    ue_probabilities = calculate_probabilities(ue_data, "UE")
    debt_probabilities = calculate_probabilities(ue_data, "DEBT")

    print("GDP Probabilities:\n", gdp_probabilities)
    print("Unemployment Rate Probabilities:\n", ue_probabilities)
    print("US debt:\n", debt_probabilities)

    combined_df = combine_probabilities(
        dataframes=[gdp_probabilities, ue_probabilities, debt_probabilities],
        category_columns=['GDP', 'UE', 'DEBT'],
        probability_columns=[PROBABILITY_DEMOCRATS, PROBABILITY_REPUBLICANS]
    )

    print("\n", combined_df)
    return gdp_probabilities, ue_probabilities, debt_probabilities, combined_df


def determine_category(value, file_path):
    """
    Determine the category (low, medium, high) for a given value based on thresholds from a file.

    Parameters:
        value (float): The input number to categorize.
        file_path (str): Path to the JSON file containing thresholds.

    Returns:
        str: The category ('low', 'medium', 'high') the value belongs to.
    """
    # Load the JSON file
    categorized_data = pd.read_json(file_path)
    # Extract thresholds
    thresholds = categorized_data.get("thresholds", {})

    # Check which category the value belongs to
    for category, (lower, upper) in thresholds.items():
        # Handle null values as -inf or inf for bounds
        lower = float('-inf') if lower is None else lower
        upper = float('inf') if upper is None else upper

        if lower <= value < upper:
            return category

    return "Value does not fit into any category"


def benchmark_helper(gdp_value, ue_value, debt_value):
    gdp_table, ue_table, debt_table, _ = create_combined_probabilities()

    input_data = {
        'GDP': gdp_table,
        'UE': ue_table,
        'DEBT': debt_table
    }

    model, inference_bench = create_bayes_network(input_data)

    gdp_category = determine_category(gdp_value, GDP_FILE_PATH_CATEGORIES)
    print(f"The value {gdp_value} belongs to GDP category: {gdp_category}")

    ue_category = determine_category(ue_value, UE_FILE_PATH_CATEGORIES)
    print(f"The value {ue_value} belongs to Unemployment category: {ue_category}")

    debt_category = determine_category(debt_value, DEBT_FILE_PATH_CATEGORIES)
    print(f"The value {debt_value} belongs to US debt category: {ue_category}")

    prediction_result = inference_bench.query(variables=['Party'],
                                              evidence={'GDP': gdp_category, 'UE': ue_category, 'DEBT': debt_category})
    print(prediction_result)
    return prediction_result


if __name__ == "__main__":
    gdp_cpd, ue_cpd, debt_cpd, combined_cpd = create_combined_probabilities()

    feature_data = {
        'GDP': gdp_cpd,
        'UE': ue_cpd,
        'DEBT': debt_cpd
    }

    model, inference = create_bayes_network(feature_data)

    # value_to_check = 3.83 # 2024
    # value_to_check = 1.48 # 2020
    value_to_check_gdp = 2.33  # 2016
    category_gdp = determine_category(value_to_check_gdp, GDP_FILE_PATH_CATEGORIES)
    print(f"The value {value_to_check_gdp} belongs to GDP category: {category_gdp}")

    # value_to_check = 4.16 # 2024
    # value_to_check = 5.0 # 2020
    value_to_check_ue = 5.92  # 2016
    category_ue = determine_category(value_to_check_ue, UE_FILE_PATH_CATEGORIES)
    print(f"The value {value_to_check_ue} belongs to Unemployment category: {category_ue}")

    # value_to_check_debt = 0.0508  # 2024
    # value_to_check_debt = 0.0847  # 2020
    value_to_check_debt = 0.0712  # 2016
    category_debt = determine_category(value_to_check_debt, DEBT_FILE_PATH_CATEGORIES)
    print(f"The value {value_to_check_debt} belongs to US debt category: {category_debt}")

    query_result = inference.query(variables=['Party'],
                                   evidence={'GDP': category_gdp, 'UE': category_ue, 'DEBT': category_debt})
    print(query_result)
