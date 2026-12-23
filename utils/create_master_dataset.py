
import ast
import re
from pathlib import Path

import pandas as pd

try:
    from .data_preprocessing import clean_ingredient_list
except ImportError:
    from data_preprocessing import clean_ingredient_list


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

FOOD_PATH = DATA_DIR / "optimized_food_recipes.csv"
PURNA_PATH = DATA_DIR / "purnas-kitchen-recipes.csv"
OUTPUT_PATH = DATA_DIR / "master_recipes.csv"

FOOD_SAMPLE_SIZE = 324
PURNA_SAMPLE_SIZE = 76
EXPECTED_TOTAL = 400

RANDOM_STATE = 42


# ==========================================
# SAFE PARSING
# ==========================================

def safe_parse(value):

    if isinstance(value, (list, tuple, set)):
        return list(value)

    if value is None:
        return []

    if isinstance(value, float) and pd.isna(value):
        return []

    try:
        parsed = ast.literal_eval(str(value))

        if isinstance(parsed, (list, tuple, set)):
            return list(parsed)

    except (ValueError, SyntaxError, TypeError):
        pass

    return []


# ==========================================
# INGREDIENT CLEANING
# ==========================================

def clean_food_ingredients(value):

    parsed = safe_parse(value)

    return clean_ingredient_list(parsed)


SECTION_LABELS = {
    "filling", "batter", "topping", "dough",
    "garnish", "sauce", "marinade",
    "seasoning", "ingredients"
}


def parse_purna_ingredients(value):

    ingredients = []

    if not isinstance(value, str):
        return ingredients

    for raw_line in value.splitlines():

        line = raw_line.strip()

        if not line or line.lower() == "nan":
            continue

        line = re.sub(r"^[-•*]\s*", "", line)

        if line.rstrip(":").strip().lower() in SECTION_LABELS:
            continue

        if ":" in line:

            prefix, remainder = line.split(":", 1)

            if prefix.strip().lower() in SECTION_LABELS:
                line = remainder.strip()

        cleaned = clean_ingredient_list([line])

        for ingredient in cleaned:

            if ingredient and ingredient not in ingredients:
                ingredients.append(ingredient)

    return ingredients


# ==========================================
# STEP PARSING - FIXED
# ==========================================

def parse_steps(value):

    if isinstance(value, (list, tuple)):
        return [
            str(step).strip()
            for step in value
            if str(step).strip()
        ]

    if value is None:
        return []

    if isinstance(value, float) and pd.isna(value):
        return []

    text = str(value).strip()

    if not text or text.lower() == "nan":
        return []

    # First try parsing serialized Python list
    try:

        parsed = ast.literal_eval(text)

        if isinstance(parsed, (list, tuple)):

            return [
                str(step).strip()
                for step in parsed
                if str(step).strip()
            ]

    except (ValueError, SyntaxError, TypeError):
        pass

    # Parse numbered steps
    numbered = re.split(
        r"(?m)^\s*\d+\s*[\.)]\s*",
        text
    )

    if len(numbered) > 1:

        return [
            re.sub(r"\s+", " ", step).strip()
            for step in numbered
            if step.strip()
        ]

    # Fallback: separate lines
    lines = [
        re.sub(r"\s+", " ", line).strip()
        for line in text.splitlines()
        if line.strip()
    ]

    if lines:
        return lines

    return [text]


# ==========================================
# RECIPE NAME
# ==========================================

def clean_recipe_name(value):

    if value is None:
        return ""

    if pd.isna(value):
        return ""

    return re.sub(r"\s+", " ", str(value)).strip()


# ==========================================
# COLUMN VALIDATION
# ==========================================

def validate_columns(data, required, dataset_name):

    missing = sorted(set(required) - set(data.columns))

    if missing:

        raise ValueError(
            f"{dataset_name} dataset missing columns: {missing}"
        )


# ==========================================
# FOOD.COM DATASET
# ==========================================

def prepare_food_dataset(food):

    print("\nSelecting Food.com recipes...")

    food = food.copy()

    food["minutes"] = pd.to_numeric(
        food["minutes"],
        errors="coerce"
    )

    food["name"] = food["name"].apply(clean_recipe_name)

    food["parsed_ingredients"] = food[
        "normalized_ingredients"
    ].apply(clean_food_ingredients)

    food["parsed_original_ingredients"] = food[
        "ingredients"
    ].apply(safe_parse)

    food["parsed_steps"] = food["steps"].apply(parse_steps)

    print(
        "Valid cooking times:",
        int(food["minutes"].between(5, 120).sum())
    )

    print(
        "Valid ingredient lists:",
        int(food["parsed_ingredients"].apply(
            lambda x: 3 <= len(x) <= 20
        ).sum())
    )

    print(
        "Valid original ingredients:",
        int(food["parsed_original_ingredients"].apply(len).gt(0).sum())
    )

    print(
        "Recipes with 3 or more steps:",
        int(food["parsed_steps"].apply(len).ge(3).sum())
    )

    # Apply filters
    food = food[
        food["minutes"].between(5, 120)
        & food["name"].ne("")
        & food["parsed_ingredients"].apply(
            lambda items: 3 <= len(items) <= 20
        )
        & food["parsed_original_ingredients"].apply(len).gt(0)
        & food["parsed_steps"].apply(len).ge(3)
    ].copy()

    food["name_key"] = (
        food["name"].str.casefold().str.strip()
    )

    food = food.drop_duplicates(
        subset="name_key",
        keep="first"
    )

    print("Food.com recipes after filters:", len(food))

    if len(food) < FOOD_SAMPLE_SIZE:

        raise ValueError(
            f"Only {len(food)} Food.com recipes passed filters. "
            f"Required: {FOOD_SAMPLE_SIZE}. "
            "Check the diagnostic counts above."
        )

    food = food.sample(
        n=FOOD_SAMPLE_SIZE,
        random_state=RANDOM_STATE
    ).reset_index(drop=True)

    records = []

    for _, row in food.iterrows():

        ingredients = clean_ingredient_list(
            row["parsed_ingredients"]
        )

        records.append({

            "id": "food_" + str(row["id"]),

            "name": row["name"],

            "minutes": int(row["minutes"]),

            "normalized_ingredients": ingredients,

            "ingredient_count": len(ingredients),

            "ingredients": row["parsed_original_ingredients"],

            "steps": row["parsed_steps"],

            "cuisine": "International",

            "source": "Food.com",

            "servings": ""

        })

    return records


# ==========================================
# PURNA'S KITCHEN DATASET
# ==========================================

def prepare_purna_dataset(purna):

    print("\nPreparing Purna's Kitchen recipes...")

    records = []

    for index, row in purna.iterrows():

        recipe_name = clean_recipe_name(
            row["recipe_name"]
        )

        if not recipe_name:
            continue

        ingredients = parse_purna_ingredients(
            row["ingredients"]
        )

        steps = parse_steps(row["steps"])

        try:
            cooking_time = float(row["total_time_min"])
        except (ValueError, TypeError):
            continue

        if pd.isna(cooking_time) or cooking_time <= 0:
            continue

        if not ingredients or not steps:
            continue

        raw_ingredients = [
            line.strip()
            for line in str(row["ingredients"]).splitlines()
            if line.strip()
        ]

        records.append({

            "id": "purna_" + str(index + 1),

            "name": recipe_name,

            "minutes": int(cooking_time),

            "normalized_ingredients": ingredients,

            "ingredient_count": len(ingredients),

            "ingredients": raw_ingredients,

            "steps": steps,

            "cuisine": str(row["category"]).strip(),

            "source": "Purna's Kitchen",

            "servings": str(row["servings"]).strip()

        })

    # Preserve the requested 76 recipes
    if len(records) != PURNA_SAMPLE_SIZE:

        raise ValueError(
            f"Expected {PURNA_SAMPLE_SIZE} Purna recipes, "
            f"but only {len(records)} passed validation."
        )

    return records


# ==========================================
# MAIN
# ==========================================

def main():

    print("Loading datasets...")

    if not FOOD_PATH.exists():

        raise FileNotFoundError(
            f"Food.com dataset not found: {FOOD_PATH}"
        )

    if not PURNA_PATH.exists():

        raise FileNotFoundError(
            f"Purna's Kitchen dataset not found: {PURNA_PATH}"
        )

    food = pd.read_csv(FOOD_PATH)

    purna = pd.read_csv(PURNA_PATH)

    print("Available Food.com recipes:", len(food))

    print("Purna's Kitchen recipes:", len(purna))

    validate_columns(
        food,
        {
            "minutes",
            "normalized_ingredients",
            "steps",
            "ingredients",
            "name",
            "id"
        },
        "Food.com"
    )

    validate_columns(
        purna,
        {
            "ingredients",
            "steps",
            "recipe_name",
            "total_time_min",
            "category",
            "servings"
        },
        "Purna's Kitchen"
    )

    food_records = prepare_food_dataset(food)

    purna_records = prepare_purna_dataset(purna)

    print("\nCombining datasets...")

    master = pd.DataFrame(
        food_records + purna_records
    )

    if len(master) != EXPECTED_TOTAL:

        raise ValueError(
            f"Expected {EXPECTED_TOTAL} recipes before "
            f"deduplication, got {len(master)}."
        )

    master["name"] = master["name"].apply(
        clean_recipe_name
    )

    master["name_key"] = (
        master["name"].str.casefold().str.strip()
    )

    # Check duplicate names before removing anything
    duplicates = master[
        master.duplicated("name_key", keep=False)
    ]

    if not duplicates.empty:

        print(
            "\nWarning: Duplicate recipe names found:"
        )

        print(
            duplicates[["name", "source"]].to_string(index=False)
        )

        raise ValueError(
            "Duplicate names detected. Resolve them before "
            "creating the exact 400-recipe dataset."
        )

    master = master.drop(
        columns=["name_key"]
    )

    # Normalize both datasets consistently
    master["normalized_ingredients"] = master[
        "normalized_ingredients"
    ].apply(clean_ingredient_list)

    master["ingredient_count"] = master[
        "normalized_ingredients"
    ].apply(len)

    # Final validation
    master = master[
        master["name"].ne("")
        & master["normalized_ingredients"].apply(len).gt(0)
        & master["steps"].apply(len).gt(0)
    ].reset_index(drop=True)

    if len(master) != EXPECTED_TOTAL:

        raise ValueError(
            f"Final dataset contains {len(master)} recipes "
            f"instead of exactly {EXPECTED_TOTAL}."
        )

    # Save
    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    master.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("\nMASTER DATASET CREATED!")
    print("=" * 45)

    print("Total recipes:", len(master))

    print(
        "Food.com recipes:",
        int(master["source"].eq("Food.com").sum())
    )

    print(
        "Purna's Kitchen recipes:",
        int(master["source"].eq("Purna's Kitchen").sum())
    )

    for recipe_name in [
        "Khandvi",
        "Batata Wada",
        "Garlic Naan on Tawa"
    ]:

        result = master[
            master["name"].str.contains(
                recipe_name,
                case=False,
                na=False
            )
        ]

        print(f"\n{recipe_name} ingredient check:")

        if not result.empty:

            print(
                result[
                    [
                        "name",
                        "normalized_ingredients",
                        "ingredient_count"
                    ]
                ].to_string(index=False)
            )

        else:
            print("Recipe not found.")

    print("\nMissing values:")

    print(
        master[
            [
                "name",
                "minutes",
                "normalized_ingredients",
                "steps"
            ]
        ].isnull().sum()
    )

    print("\nSample recipes:")

    print(
        master[
            [
                "name",
                "minutes",
                "ingredient_count",
                "source"
            ]
        ].head(10).to_string(index=False)
    )

    print(f"\nSaved: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
