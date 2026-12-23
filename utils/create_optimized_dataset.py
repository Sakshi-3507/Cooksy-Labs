
import ast
import pandas as pd
import random
from pathlib import Path

# ==========================================
# PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = BASE_DIR / "data" / "cleaned_recipes.csv"
OUTPUT_PATH = BASE_DIR / "data" / "optimized_food_recipes.csv"

SAMPLE_SIZE = 324
RANDOM_STATE = 42


# ==========================================
# SAFE LIST PARSER
# ==========================================

def parse_list(value):
    if isinstance(value, list):
        return value

    if pd.isna(value):
        return []

    try:
        result = ast.literal_eval(str(value))
        if isinstance(result, list):
            return result
    except (ValueError, SyntaxError):
        pass

    return []


# ==========================================
# MAIN
# ==========================================

def main():

    print("Loading cleaned Food.com dataset...")

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_PATH}"
        )

    df = pd.read_csv(INPUT_PATH)

    print("Original recipes:", len(df))

    required = ["name", "minutes", "ingredients", "steps"]

    for column in required:
        if column not in df.columns:
            raise ValueError(
                f"Required column missing: {column}"
            )

    # Parse ingredient and step lists
    df["ingredients"] = df["ingredients"].apply(parse_list)
    df["steps"] = df["steps"].apply(parse_list)

    # Remove invalid names
    df = df.dropna(subset=["name"])
    df["name"] = df["name"].astype(str).str.strip()
    df = df[df["name"] != ""]

    # Cooking time filter
    df["minutes"] = pd.to_numeric(
        df["minutes"], errors="coerce"
    )

    df = df[
        (df["minutes"] >= 5) &
        (df["minutes"] <= 120)
    ]

    print("After cooking time filter:", len(df))

    # Ingredient count filter
    df["ingredient_count"] = df["ingredients"].apply(len)

    df = df[
        (df["ingredient_count"] >= 3) &
        (df["ingredient_count"] <= 20)
    ]

    print("After ingredient filter:", len(df))

    # Step count filter
    df["step_count"] = df["steps"].apply(len)

    df = df[df["step_count"] >= 3]

    print("After steps filter:", len(df))

    # Remove empty recipes
    df = df[
        (df["ingredients"].apply(len) > 0) &
        (df["steps"].apply(len) > 0)
    ]

    # Remove duplicate recipe names
    df = df.drop_duplicates(
        subset=["name"], keep="first"
    )

    print("Valid unique recipes:", len(df))

    if len(df) < SAMPLE_SIZE:
        print(
            f"Warning: Only {len(df)} recipes available."
        )
        sample_size = len(df)
    else:
        sample_size = SAMPLE_SIZE

    # Select reproducible sample
    df = df.sample(
        n=sample_size,
        random_state=RANDOM_STATE
    ).reset_index(drop=True)

    # Preserve original ingredients and steps
    df["original_ingredients"] = df["ingredients"].apply(
        lambda x: str(x)
    )

    # Save list columns in a readable serialized format
    df["ingredients"] = df["ingredients"].apply(str)
    df["steps"] = df["steps"].apply(str)

    # Save dataset
    OUTPUT_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    df.to_csv(OUTPUT_PATH, index=False)

    print("\nOPTIMIZED DATASET CREATED!")
    print("================================")
    print("Total recipes:", len(df))
    print("Saved at:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
