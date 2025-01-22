from itertools import product
from pathlib import Path

import pandas as pd
from pandas import DataFrame
from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination
from pgmpy.models import BayesianNetwork

PROBABILITY_DEMOCRATS = 'P(Democrats)'
PROBABILITY_REPUBLICANS = 'P(Republicans)'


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

    gdp_data = pd.read_json(gdp_avg_over_4_years_path)
    ue_data = pd.read_json(ue_avg_over_4_years_path)

    gdp_probabilities = calculate_probabilities(gdp_data, "GDP")
    ue_probabilities = calculate_probabilities(ue_data, "UE")

    print("GDP Probabilities:\n", gdp_probabilities)
    print("Unemployment Rate Probabilities:\n", ue_probabilities)

    combined_df = combine_probabilities(
        dataframes=[gdp_probabilities, ue_probabilities],
        category_columns=['GDP', 'UE'],
        probability_columns=[PROBABILITY_DEMOCRATS, PROBABILITY_REPUBLICANS]
    )

    print("\n", combined_df)
    return gdp_probabilities, ue_probabilities, combined_df


if __name__ == "__main__":
    gdp_cpd, ue_cpd, combined_cpd = create_combined_probabilities()

    feature_data = {
        'GDP': gdp_cpd,
        'UE': ue_cpd
    }

    model, inference = create_bayes_network(feature_data)

    query_result = inference.query(variables=['Party'], evidence={'GDP': 'low', 'UE': 'high'})
    print(query_result)
