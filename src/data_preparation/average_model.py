import json
from pathlib import Path

import numpy as np
from matplotlib import pyplot as plt
from scipy.stats import beta


def apply_average_model_and_visualize(file_path_1, category_1, file_path_2, category_2, output_dir):
    """
    Apply the average model to combine two data points and visualize the result.

    Args:
        file_path_1 (Path): Path to the first JSON file.
        category_1 (str): Category name in the first file.
        file_path_2 (Path): Path to the second JSON file.
        category_2 (str): Category name in the second file.
        output_dir (str): Directory to save the visualization.

    Returns:
        None
    """
    # Load data from files
    with open(file_path_1, 'r') as file1:
        data1 = json.load(file1)

    with open(file_path_2, 'r') as file2:
        data2 = json.load(file2)

    # Extract alpha and beta values
    alpha1 = data1[category_1]['alpha']
    beta1 = data1[category_1]['beta']
    all_elections1 = (alpha1 + beta1) - 2

    alpha2 = data2[category_2]['alpha']
    beta2 = data2[category_2]['beta']
    all_elections2 = (alpha2 + beta2) - 2

    print(alpha1, beta1, all_elections1)
    print(alpha2, beta2, all_elections2)

    # Calculate average alpha and beta
    alpha_avg = ((all_elections1 * alpha1) + (all_elections2 * alpha2)) / (all_elections1 + all_elections2)
    beta_avg = ((all_elections1 * beta1) + (all_elections2 * beta2)) / (all_elections1 + all_elections2)

    # alpha_avg = (alpha1 + alpha2) / 2
    # beta_avg = (beta1 + beta2) / 2

    # Visualize the combined Beta distribution
    x = np.linspace(0, 1, 1000)
    y = beta.pdf(x, beta_avg, alpha_avg)

    plt.figure()
    plt.plot(x, y, label=f"\u03B1={alpha_avg:.2f}, \u03B2={beta_avg:.2f}")
    plt.axvspan(x.min(), 0.5, facecolor='lightblue', alpha=0.5, label='DEMOCRATS')
    plt.axvspan(0.5, x.max(), facecolor='#FFAAAA', alpha=0.5, label='REPUBLICANS')
    plt.title(f"Average Beta Distribution: {category_1} & {category_2}")
    plt.xlabel("Probability")
    plt.ylabel("Density")
    plt.legend()

    # Save the plot
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    plot_path = Path(output_dir) / f"average_beta_{category_1}_{category_2}.png"
    plt.savefig(plot_path)
    plt.close()

    print(f"Saved average beta distribution plot to {plot_path}")


if __name__ == "__main__":
    ue_low = Path("./data/beta-distribution/plots/data/values_ue_over_4_years.json")
    ue_low_category = "Category 1"

    gdp_high = Path("./data/beta-distribution/plots/data/values_gdp_avg_over_4_years.json")
    gdp_high_category = "Category 3"

    apply_average_model_and_visualize(ue_low, ue_low_category, gdp_high, gdp_high_category, "./")
