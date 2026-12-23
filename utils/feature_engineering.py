
import pandas as pd
import ast

# Load cleaned recipe dataset
df = pd.read_csv("data/cleaned_recipes.csv")

# Convert ingredient lists from text into Python lists
df["normalized_ingredients"] = df["normalized_ingredients"].apply(
    ast.literal_eval
)

# Remove duplicate normalized ingredients while preserving order
df["normalized_ingredients"] = df["normalized_ingredients"].apply(
    lambda ingredients: list(dict.fromkeys(ingredients))
)

# Calculate unique ingredient count
df["ingredient_count"] = df["normalized_ingredients"].apply(len)

# Convert cooking time into numeric format
df["minutes"] = pd.to_numeric(df["minutes"], errors="coerce")

# Extract useful recipe features
features = df[
    [
        "id",
        "name",
        "minutes",
        "normalized_ingredients",
        "ingredient_count",
        "tags",
        "nutrition"
    ]
].copy()

# Remove invalid and extreme cooking times
original_count = len(features)

features = features[
    (features["minutes"] > 0) &
    (features["minutes"] <= 1440)
].copy()

removed_count = original_count - len(features)

print("\n--- FEATURE ENGINEERING COMPLETED ---")
print("Original recipes:", original_count)
print("Removed extreme cooking times:", removed_count)
print("Final recipes:", len(features))

# Save updated feature dataset
features.to_csv("data/recipe_features.csv", index=False)

print("Unique ingredient counts updated successfully!")
