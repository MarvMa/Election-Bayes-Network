import pandas as pd
from scipy.stats import chi2_contingency, f_oneway
from pgmpy.models import BayesianNetwork
from pgmpy.estimators import HillClimbSearch, BicScore
from pgmpy.inference import VariableElimination
from sklearn.feature_selection import mutual_info_classif
import matplotlib.pyplot as plt

# ---- 1. Datenvorbereitung ----
# Beispiel-Datensatz laden (CSV-Datei mit 'election_result', 'income_level', 'education_level', etc.)
data = pd.read_csv("historical_election_data.csv")

# Sicherstellen, dass die Zielvariable kategorisch ist
data['election_result'] = data['election_result'].astype('category')

# Überblick über die Daten
print(data.head())

# ---- 2. Statistische Tests ----

# Chi-Square-Test: Categorical Variable vs. Election Result
def chi_square_test(param, target):
    contingency_table = pd.crosstab(data[param], data[target])
    chi2, p, _, _ = chi2_contingency(contingency_table)
    print(f"Chi-Square Test for {param}: Chi2={chi2}, p-value={p}")
    return p < 0.05

# ANOVA: Continuous Variable vs. Election Result
def anova_test(param, target):
    unique_values = data[target].unique()
    groups = [data[data[target] == val][param] for val in unique_values]
    f_stat, p_value = f_oneway(*groups)
    print(f"ANOVA Test for {param}: F-Statistic={f_stat}, p-value={p_value}")
    return p_value < 0.05

# Tests durchführen
print("\n--- Statistische Tests ---")
for column in data.columns:
    if column != 'election_result':
        if data[column].dtype.name == 'category' or data[column].nunique() < 10:
            chi_square_test(column, 'election_result')
        else:
            anova_test(column, 'election_result')

# ---- 3. Mutual Information zur Bewertung von Feature-Wichtigkeit ----
X = data.drop(columns=['election_result'])
y = data['election_result'].cat.codes

mi_scores = mutual_info_classif(X, y, discrete_features=True)
feature_importance = pd.Series(mi_scores, index=X.columns).sort_values(ascending=False)
print("\nFeature Importance based on Mutual Information:\n", feature_importance)

# ---- 4. Bayessches Netz ----

# Struktur lernen
hc = HillClimbSearch(data)
best_model = hc.estimate(scoring_method=BicScore(data))

# Bayessches Netz erstellen
model = BayesianNetwork(best_model.edges())
print("\nGelerntes Bayessches Netz:\n", model.edges())

# Parameter lernen
from pgmpy.estimators import MaximumLikelihoodEstimator
model.fit(data, estimator=MaximumLikelihoodEstimator)

# ---- 5. Bedingte Abfragen ----
inference = VariableElimination(model)

# Beispiel-Abfrage: Wie beeinflusst ein hohes Einkommen das Wahlergebnis?
query_result = inference.map_query(variables=['election_result'], evidence={'income_level': 'high'})
print("\nBedingte Wahrscheinlichkeiten:\n", query_result)

# ---- 6. Visualisierung ----

# Netzstruktur plotten
from pgmpy.visualization import plot_model
plot_model(model, node_color="lightblue", show_labels=True)
plt.show()
