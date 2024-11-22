import pandas as pd

def load_file(file_path):
    """
    Load a single CSV file.
    """
    try:
        df = pd.read_csv(file_path)
        print(f"Loaded file: {file_path} with {df.shape[0]} rows and {df.shape[1]} columns.")
        return df
    except Exception as e:
        print(f"Failed to load {file_path}: {e}")
        return None


def clean_data(df, target_column=None, categorical_columns=None, numeric_columns=None):
    """
    Clean a single dataframe.
    - Fills missing values.
    - Converts data types.
    """
    # Drop rows where the target column is missing
    if target_column and target_column in df.columns:
        df = df.dropna(subset=[target_column])

    # Fill missing values for categorical columns
    if categorical_columns:
        for col in categorical_columns:
            if col in df.columns and df[col].isnull().sum() > 0:
                mode_value = df[col].mode()[0]
                df[col].fillna(mode_value, inplace=True)
                print(f"Filled missing values in '{col}' with mode: {mode_value}")
            if col in df.columns:
                df[col] = df[col].astype('category')

    # Fill missing values for numeric columns
    if numeric_columns:
        for col in numeric_columns:
            if col in df.columns and df[col].isnull().sum() > 0:
                median_value = df[col].median()
                df[col].fillna(median_value, inplace=True)
                print(f"Filled missing values in '{col}' with median: {median_value}")
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

    return df


def save_cleaned_data(df, output_path):
    """
    Save the cleaned dataframe to a CSV file.
    """
    df.to_csv(output_path, index=False)
    print(f"Cleaned data saved to {output_path}.")


# ---- MAIN SCRIPT ----

# Step 1: Load the file
file_path = "./data/1976-2020-senate.csv"
data = load_file(file_path)

# Step 2: Clean the dataset
if data is not None:
    # Identify target, categorical, and numeric columns
    target_column = "candidatevotes"  # Adjust based on your dataset
    categorical_columns = ["party", "state", "candidate"]  # Adjust based on your dataset
    numeric_columns = ["totalvotes", "candidatevotes"]  # Adjust based on your dataset

    cleaned_data = clean_data(data, target_column, categorical_columns, numeric_columns)

    # Step 3: Save the cleaned data
    output_path = "./data/cleaned_senate_data.csv"
    save_cleaned_data(cleaned_data, output_path)
