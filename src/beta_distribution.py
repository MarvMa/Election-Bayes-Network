import json

import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import beta
import matplotlib.pyplot as plt


def fit_beta_distribution(alpha_probs, beta_probs):
    """
    Fits a beta distribution to the given probabilities for alpha and beta.

    Args:
        alpha_probs (list): List of probabilities for alpha (e.g., Democrats).
        beta_probs (list): List of probabilities for beta (e.g., Republicans).

    Returns:
        dict: Alpha and beta parameters of the fitted distribution.
    """
    if len(alpha_probs) != len(beta_probs) or len(alpha_probs) < 2:
        raise ValueError("Mismatch in probabilities length or not enough data points.")

    # Aggregate probabilities by summing over all years
    alpha_sum = sum(alpha_probs)
    beta_sum = sum(beta_probs)

    return {"alpha": alpha_sum, "beta": beta_sum}


# def process_election_results(election_results_path):
#     """
#     Processes election results to map years to winning parties.

#     Args:
#         election_results_path (str): Path to the election results CSV file.

#     Returns:
#         dict: Mapping of years to winning party.
#     """
#     df = pd.read_csv(election_results_path)
#     return dict(zip(df["year"], df["party_simplified"]))


def  calculate_yearly_probabilities(feature_data, election_results, column_to_categorize):
    """
    Calculate probabilities of election outcomes based on unemployment data.

    Args:
        feature_data (pd.DataFrame): DataFrame containing feature_data rates by year.
        election_results (dict): Mapping of years to parties.
        column_to_categorize: Column name to categorize.

    Returns:
        tuple: Lists of probabilities for alpha (Democrats) and beta (Republicans).
    """
    #todo: add electorial votes to beta dist
    alpha_probs = [1]  # Probabilities for Democrats
    beta_probs = [1]  # Probabilities for Republicans
    electorial_votes_total = 538

    print("DEBUGGG: ", feature_data.columns)
    print("DEBUGGG: ", feature_data.head(3))

    for index, row in feature_data.iterrows():
        print("debuuug", row["party_simplified"])

        # Assign probabilities based on unemployment rate"s effect on each party
        if row["party_simplified"] == "DEMOCRAT":
            alpha_probs.append(row["electoralvotes"] / electorial_votes_total)
            beta_probs.append((electorial_votes_total - row["electoralvotes"]) / electorial_votes_total)

        elif row["party_simplified"] == "REPUBLICAN":
            alpha_probs.append((electorial_votes_total - row["electoralvotes"]) / electorial_votes_total)
            beta_probs.append(row["electoralvotes"] / electorial_votes_total)

    print(alpha_probs)
    print(beta_probs)
    return alpha_probs, beta_probs


def calculate_yearly_probabilities_using_categories(feature_data, election_results, column_to_categorize):
    """
    Calculate probabilities of election outcomes based on categorized data.

    Args:
        feature_data (pd.DataFrame): DataFrame containing categorized feature_data rates by year.
        election_results (dict): Mapping of years to parties.
        column_to_categorize: Column name to categorize.

    Returns:
        tuple: Lists of probabilities for alpha (Democrats) and beta (Republicans).
    """


    print("DEBUGGG: ", feature_data.columns)
    print("DEBUGGG: ", election_results.columns)
    category_probs = {}

    for category_name, categorized_values in feature_data["categorized_data"].items():
        alpha_probs = [1]  # Probabilities for Democrats
        beta_probs = [1]  # Probabilities for Republicans
        electorial_votes_total = 538

        for entry in categorized_values:
            year = entry["year"]

            if election_results[year] == "DEMOCRAT":
                alpha_probs.append(election_results["electoralvotes"] / electorial_votes_total)
                beta_probs.append((electorial_votes_total - election_results["electoralvotes"]) / electorial_votes_total)
            elif election_results[year] == "REPUBLICAN":
                alpha_probs.append((electorial_votes_total - election_results["electoralvotes"]) / electorial_votes_total)
                beta_probs.append(election_results["electoralvotes"] / electorial_votes_total)


            category_probs[category_name] = {
                "alpha": alpha_probs,
                "beta": beta_probs
            }

    return category_probs


def visualize_beta_distribution(alpha, beta_param, output_dir, feature_data_name):
    """
    Visualize the beta distribution based on the aggregated probabilities.

    Args:
        alpha (float): Alpha parameter of the beta distribution (Democrats).
        beta_param (float): Beta parameter of the beta distribution (Republicans).
        output_dir (str): Directory to save the plot.

    Returns:
        None
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    x = np.linspace(0, 1, 1000)
    y = beta.pdf(x, alpha, beta_param)

    plt.figure(figsize=(10, 6))

    plt.plot(x, y, label=f"\u03B1={alpha:.2f}, \u03B2={beta_param:.2f}")
    plt.axvspan(x.min(), 0.5, facecolor="lightblue", alpha=0.5, label="DEMOCRATS")
    plt.axvspan(0.5, x.max(), facecolor="#FFAAAA", alpha=0.5, label="REPUBLICANS")
    plt.title(f"Beta Distribution {feature_data_name}")
    plt.xlabel("Probability")
    plt.ylabel("Density")
    plt.legend(fontsize=11)
    plt.grid(alpha=0.4)

    # Save the plot
    plot_path = Path(output_dir) / f"beta_distribution_{feature_data_name}.png"
    plt.savefig(plot_path)
    plt.close()
    print(f"Saved beta distribution plot to {plot_path}")



def create_beta_dist_plots(alpha_d, beta_d, alpha_r, beta_r, output_dir, feature_data_name):
  """
    Visualize the beta distribution based on the aggregated probabilities.

    Args:
        alpha_d (float): Alpha parameters of the beta distribution for democrats.
        beta_d (float): Beta parameters of the beta distribution for democrats.
        alpha_r (float): Alpha parameters of the beta distribution for republicans.
        beta_r (float): Beta parameters of the beta distribution for republicans.
        output_dir (str): Directory to save the plot.

    Returns:
        None
  """
  x = np.linspace(0, 1, 1000)

  y_d = beta.pdf(x, alpha_d, beta_d)
  y_r = beta.pdf(x, alpha_r, beta_r)

  plt.figure(figsize=(10, 6))

  plt.plot(x, y_d, color="blue", lw=2, label=f"Democrats: \u03B1={alpha_d:.2f}, \u03B2={beta_d:.2f})")
  plt.fill_between(x, y_d, color="blue", alpha=0.2)

  plt.plot(x, y_r, color="red", lw=2, label=f"Republicans: \u03B1={alpha_r:.2f}, \u03B2={beta_r:.2f})")
  plt.fill_between(x, y_r, color="red", alpha=0.2)

  plt.title(f"Beta distribution for {feature_data_name}")
  plt.xlabel("Probability", fontsize=12)
  plt.ylabel("Density", fontsize=12)

  plt.legend(fontsize=12)
  plt.grid(alpha=0.4)

  plot_path = Path(output_dir) / f"beta_distribution_{feature_data_name}.png"
  plt.savefig(plot_path)
  plt.close()
  print(f"Saved beta distribution plot to {plot_path}")


def get_threshold_range(categorized_data, category):
    """
    Gibt den Bereich für die angegebene Kategorie als String zurück.

    Parameter:
        categorized_data (pd.DataFrame): Pandas DataFrame mit Thresholds und Kategorien.
        category (str): Die Kategorie, für die der Bereich ausgegeben werden soll.

    Rückgabe:
        str: Bereich als String, z.B. "null < 5.0" oder "5.0 <= 6.0".
    """
    thresholds = categorized_data.get("thresholds", {})
    if category in thresholds:
        lower, upper = thresholds[category]
        if lower is None:
            # return f"0.0<{upper}"
            return "low"
        elif upper is None:
            # return f"{lower}<=X"
            return "medium"
        else:
            # return f"{lower}<={upper}"
            return "high"
    return "Kategorie nicht gefunden"


def save_alpha_beta_values(category_probs, column_to_categorize, output_dir):
    """
    Save alpha and beta values for each category into a JSON file.

    Args:
        category_probs (dict): Dictionary containing alpha and beta values for each category.
        output_file (str): Path to the output JSON file.

    Returns:
        None
    """
    output_file = output_dir / f"data/values_{column_to_categorize}.json"  # Save to file
    feature_data = {}

    for category_name, probs in category_probs.items():
        alpha_sum = sum(probs["alpha"])
        beta_sum = sum(probs["beta"])

        feature_data[category_name] = {
            "alpha": alpha_sum,
            "beta": beta_sum
        }

    # Save all categories for the feature to a single JSON file
    with open(output_file, "w") as file:
        json.dump(feature_data, file, indent=4)
    print(f"Saved alpha and beta values to {output_file}")


def calculate_and_visualize_distributions(feature_data_path, categorized_data_path, election_results_path, output_dir,
                                          column_to_categorize):
    """
    Calculate beta distributions and visualize them.

    Args:
        categorized_data_path:
        column_to_categorize:
        feature_data_path (str): Path to the feature data CSV.
        election_results_path (str): Path to the election results CSV.
        output_dir (str): Directory to save plots and results.

    Returns:
        None
    """
    # Load data
    feature_data = pd.read_csv(feature_data_path)
    categorized_data = pd.read_json(categorized_data_path)
    feature_data_name = Path(feature_data_path).stem
    # election_results = process_election_results(election_results_path)
    election_results = pd.read_csv(election_results_path)

    # Calculate yearly probabilities
    alpha_probs, beta_probs = calculate_yearly_probabilities(feature_data, election_results, column_to_categorize)

    # Fit beta distribution
    beta_params = fit_beta_distribution(alpha_probs, beta_probs)
    # beta_demo = fit_beta_distribution(alpha_probs, beta_probs)
    # beta_rep = fit_beta_distribution(alpha_probs, beta_probs)

    # Visualize beta distribution for the entire dataset
    visualize_beta_distribution(beta_params["alpha"], beta_params["beta"], output_dir, feature_data_name)

    # create_beta_dist_plots(beta_demo["alpha"], beta_demo["beta"], 
    #                        beta_rep["beta"], beta_rep["alpha"],
    #                        output_dir, feature_data_name)

    # Calculate yearly probabilities using categorized data
    category_probs = calculate_yearly_probabilities_using_categories(categorized_data, election_results,
                                                                     column_to_categorize)

    save_alpha_beta_values(category_probs, column_to_categorize, output_dir)
    # visualize beta distribution for each category
    for category_name, probs in category_probs.items():
        alpha_probs = probs["alpha"]
        beta_probs = probs["beta"]

        treshold_range = get_threshold_range(categorized_data, category_name)

        feature_data_name_with_category = f"{column_to_categorize}-{treshold_range}"

        beta_params = fit_beta_distribution(alpha_probs, beta_probs)
        visualize_beta_distribution(beta_params["alpha"], beta_params["beta"], output_dir,
                                    feature_data_name_with_category)
        # beta_demo = fit_beta_distribution(alpha_probs, beta_probs)
        # beta_rep = fit_beta_distribution(alpha_probs, beta_probs)
        # create_beta_dist_plots(beta_demo["alpha"], beta_demo["beta"], 
        #                 beta_rep["beta"], beta_rep["alpha"],
        #                 output_dir, feature_data_name_with_category)


