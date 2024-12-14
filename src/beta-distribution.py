import numpy as np
import pandas as pd
import json
from pathlib import Path
from scipy.stats import beta
import matplotlib.pyplot as plt

def fit_beta_distribution(probabilities):
    """
    Fits a beta distribution to the given probabilities.

    Args:
        probabilities (list): List of probabilities (0 to 1).

    Returns:
        dict: Alpha and beta parameters of the fitted distribution.
    """
    if len(probabilities) < 2:
        raise ValueError("Not enough data points to fit a beta distribution.")

    # Fit beta distribution
    try:
        a, b, _, _ = beta.fit(probabilities, floc=0, fscale=1)
        return {"alpha": a, "beta": b}
    except Exception as e:
        print(f"Error fitting beta distribution: {e}")
        return None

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
        dict: Yearly probabilities grouped by party.
    """
    probabilities = {"DEMOCRAT": [], "REPUBLICAN": []}

    for index, row in unemployment_data.iterrows():
        year = row["year"]
        unemployment_rate = row["unemployment-rate"] / 100.0  # Normalize unemployment rate

        if year not in election_results:
            continue

        party = election_results[year]

        # Assume probabilities inversely proportional to unemployment rate as a simple model
        democrat_prob = 1 - unemployment_rate
        republican_prob = unemployment_rate

        if party == "DEMOCRAT":
            probabilities["DEMOCRAT"].append(democrat_prob)
        elif party == "REPUBLICAN":
            probabilities["REPUBLICAN"].append(republican_prob)

    return probabilities

def aggregate_probabilities(probabilities):
    """
    Aggregate probabilities for all years for each party.

    Args:
        probabilities (dict): Yearly probabilities grouped by party.

    Returns:
        dict: Aggregated probabilities grouped by party.
    """
    aggregated = {"DEMOCRAT": [], "REPUBLICAN": []}

    for party, yearly_probs in probabilities.items():
        aggregated[party] = yearly_probs  # No further aggregation; use directly

    return aggregated

def visualize_beta_distributions(aggregated_probabilities, beta_distributions, output_dir):
    """
    Visualize beta distributions for aggregated probabilities.

    Args:
        aggregated_probabilities (dict): Aggregated probabilities grouped by party.
        beta_distributions (dict): Fitted beta distributions by party.
        output_dir (str): Directory to save the plots.

    Returns:
        None
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    x = np.linspace(0, 1, 1000)
    plt.figure()

    for party, params in beta_distributions.items():
        if params is None:
            continue

        alpha, beta_ = params["alpha"], params["beta"]
        y = beta.pdf(x, alpha, beta_)

        # Plot the beta distribution for the party
        plt.plot(x, y, label=f"{party}")

    plt.title("Beta Distributions by Party based on Unemployment Rates")
    plt.xlabel("Probability")
    plt.ylabel("Density")
    plt.legend()

    # Save the plot
    plot_path = Path(output_dir) / "beta_distributions_by_party.png"
    plt.savefig(plot_path)
    plt.close()
    print(f"Saved beta distributions plot to {plot_path}")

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
    yearly_probabilities = calculate_yearly_probabilities(feature_data, election_results)

    # Aggregate probabilities
    aggregated_probabilities = aggregate_probabilities(yearly_probabilities)

    # Fit beta distributions
    beta_distributions = {}
    for party, probs in aggregated_probabilities.items():
        try:
            beta_distributions[party] = fit_beta_distribution(probs)
        except ValueError as e:
            print(f"Warning: {e} for {party}. Skipping.")

    # Visualize beta distributions
    visualize_beta_distributions(aggregated_probabilities, beta_distributions, output_dir)

if __name__ == "__main__":
    feature_data_path = "./data/preprocessed/unemployment_rate_with_year.csv"
    election_results_path = "./data/preprocessed/1976-2020-election-winners.csv"
    output_dir = "./data/beta-distribution/plots"

    try:
        calculate_and_visualize_distributions(feature_data_path, election_results_path, output_dir)
    except Exception as e:
        print(f"Error: {e}")
