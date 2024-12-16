import numpy as np
import pandas as pd
import json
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

def process_election_results(election_results_path):
    """
    Processes election results to map years to winning parties.

    Args:
        election_results_path (str): Path to the election results CSV file.

    Returns:
        dict: Mapping of years to winning party.
    """
    df = pd.read_csv(election_results_path)
    return dict(zip(df['year'], df['party_simplified']))

def calculate_yearly_probabilities(unemployment_data, election_results):
    """
    Calculate probabilities of election outcomes based on unemployment data.

    Args:
        unemployment_data (pd.DataFrame): DataFrame containing unemployment rates by year.
        election_results (dict): Mapping of years to parties.

    Returns:
        tuple: Lists of probabilities for alpha (Democrats) and beta (Republicans).
    """
    alpha_probs = []  # Probabilities for Democrats
    beta_probs = []   # Probabilities for Republicans

    for index, row in unemployment_data.iterrows():
        year = row["year"]
        unemployment_rate = row["unemployment-rate"] / 100.0  # Normalize unemployment rate
        if year not in election_results:
            continue

        # Assign probabilities based on unemployment rate's effect on each party
        if election_results[year] == "DEMOCRAT":
            alpha_probs.append(1 - unemployment_rate)
            beta_probs.append(unemployment_rate)
        elif election_results[year] == "REPUBLICAN":
            alpha_probs.append(unemployment_rate)
            beta_probs.append(1 - unemployment_rate)

    return alpha_probs, beta_probs

def visualize_beta_distribution(alpha, beta_param, output_dir):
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

    plt.figure()
    plt.plot(x, y, label=f"Beta Distribution (\u03B1={alpha:.2f}, \u03B2={beta_param:.2f})")
    plt.title("Beta Distribution Based on Unemployment Rates")
    plt.xlabel("Probability")
    plt.ylabel("Density")
    plt.legend()

    # Save the plot
    plot_path = Path(output_dir) / "beta_distribution.png"
    plt.savefig(plot_path)
    plt.close()
    print(f"Saved beta distribution plot to {plot_path}")

def calculate_and_visualize_distributions(feature_data_path, election_results_path, output_dir):
    """
    Calculate beta distributions and visualize them.

    Args:
        feature_data_path (str): Path to the feature data CSV.
        election_results_path (str): Path to the election results CSV.
        output_dir (str): Directory to save plots and results.

    Returns:
        None
    """
    # Load data
    feature_data = pd.read_csv(feature_data_path)
    election_results = process_election_results(election_results_path)

    # Calculate yearly probabilities
    alpha_probs, beta_probs = calculate_yearly_probabilities(feature_data, election_results)

    # Fit beta distribution
    beta_params = fit_beta_distribution(alpha_probs, beta_probs)

    # Visualize beta distribution
    visualize_beta_distribution(beta_params["alpha"], beta_params["beta"], output_dir)

if __name__ == "__main__":
    feature_data_path = "./data/preprocessed/unemployment_rate_with_year.csv"
    election_results_path = "./data/preprocessed/1976-2020-election-winners.csv"
    output_dir = "./data/beta-distribution/plots"

    try:
        calculate_and_visualize_distributions(feature_data_path, election_results_path, output_dir)
    except Exception as e:
        print(f"Error: {e}")
