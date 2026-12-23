import ast
import re
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

try:
    from .data_preprocessing import clean_ingredient_list, normalize_ingredient
except ImportError:
    from data_preprocessing import clean_ingredient_list, normalize_ingredient


# ==========================================
# PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "recommender_recipes.csv"
VECTORIZER_PATH = BASE_DIR / "models" / "tfidf_vectorizer.pkl"
MATRIX_PATH = BASE_DIR / "models" / "tfidf_matrix.pkl"


# ==========================================
# LOAD DATA
# ==========================================

print("Loading unified recipe dataset...")

for path in [DATA_PATH, VECTORIZER_PATH, MATRIX_PATH]:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")


df = pd.read_csv(DATA_PATH)


def parse_list(value):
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


REQUIRED_COLUMNS = [
    "name",
    "minutes",
    "normalized_ingredients",
    "ingredients",
    "steps"
]

missing_columns = [
    col for col in REQUIRED_COLUMNS if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")


for column in ["normalized_ingredients", "ingredients", "steps"]:
    df[column] = df[column].apply(parse_list)


df["name"] = df["name"].fillna("").astype(str).str.strip()

df["minutes"] = pd.to_numeric(df["minutes"], errors="coerce")

df = df[
    df["name"].ne("")
    & df["minutes"].notna()
    & df["minutes"].gt(0)
].reset_index(drop=True)


# ==========================================
# REPAIR AND CLEAN INGREDIENTS
# ==========================================

def repair_ingredient_entries(ingredients):
    repaired = []

    for item in ingredients:
        text = str(item).lower().strip()

        if "baking soda" in text and "fruit salt" in text:
            repaired.append("baking soda or 1/2 tsp fruit salt")

        elif re.fullmatch(r"a?\s*of\s+hing", text):
            repaired.append("hing")

        else:
            repaired.append(item)

    return repaired


def clean_recipe_ingredients(ingredients):
    ingredients = repair_ingredient_entries(ingredients)
    return clean_ingredient_list(ingredients)


df["normalized_ingredients"] = df[
    "normalized_ingredients"
].apply(clean_recipe_ingredients)


df = df[
    df["normalized_ingredients"].apply(len).gt(0)
].reset_index(drop=True)


# ==========================================
# LOAD TRAINED MODEL
# ==========================================

tfidf = joblib.load(VECTORIZER_PATH)
tfidf_matrix = joblib.load(MATRIX_PATH)

if tfidf_matrix.shape[0] != len(df):
    raise ValueError(
        "Dataset and model row counts do not match. "
        "Run python utils/train_model.py again."
    )

if tfidf_matrix.shape[1] != len(tfidf.get_feature_names_out()):
    raise ValueError("TF-IDF feature dimensions do not match.")

print("Recipe recommendation system loaded!")
print("Total recipes:", len(df))


# ==========================================
# PANTRY STAPLES
# ==========================================

PANTRY_STAPLES = {
    "salt",
    "sugar",
    "water",
    "oil",
    "vegetable oil",
    "olive oil",
    "turmeric",
    "cumin",
    "red chili powder",
    "black pepper",
    "baking soda",
    "baking powder",
}


# ==========================================
# ALTERNATIVE INGREDIENTS
# ==========================================

REQUIREMENT_OPTIONS = {
    "kalonji or sesame seed": [
        ("kalonji",),
        ("sesame seed",)
    ],

    "tuvar lilva or green peas": [
        ("tuvar lilva",),
        ("green peas",)
    ],

    "ginger-garlic or ginger-green chilli paste": [
        ("ginger-garlic paste",),
        ("ginger", "garlic"),
        ("ginger-green chilli paste",),
        ("ginger", "green chili")
    ],

    "ginger-garlic paste": [
        ("ginger-garlic paste",),
        ("ginger", "garlic")
    ],

    "ginger-green chilli paste": [
        ("ginger-green chilli paste",),
        ("ginger", "green chili")
    ],

    "rice flour or fine semolina": [
        ("rice flour",),
        ("semolina",)
    ],

    "baking soda or 1/2 tsp fruit salt": [
        ("baking soda",),
        ("fruit salt",),
        ("eno",)
    ]
}


# ==========================================
# INGREDIENT MATCHING
# ==========================================

def get_core_ingredients(ingredients):
    cleaned = set(clean_ingredient_list(ingredients))
    cleaned.discard("")
    cleaned -= PANTRY_STAPLES
    return cleaned


def requirement_options(requirement):
    if requirement in REQUIREMENT_OPTIONS:
        return REQUIREMENT_OPTIONS[requirement]

    if " or " in requirement:
        return [
            (normalize_ingredient(option.strip()),)
            for option in requirement.split(" or ")
            if option.strip()
        ]

    return [(requirement,)]


def match_one_requirement(requirement, user_ingredients):
    for option in requirement_options(requirement):
        if all(item in user_ingredients for item in option):
            if len(option) == 1:
                return option[0]

            return " + ".join(option)

    return None


def match_recipe_ingredients(user_ingredients, recipe_ingredients):
    matched = []
    missing = []

    for requirement in sorted(recipe_ingredients):
        match = match_one_requirement(
            requirement,
            user_ingredients
        )

        if match:
            matched.append(match)
        else:
            missing.append(requirement)

    return matched, missing


def count_user_ingredient_matches(user_ingredients, matched):
    matched_tokens = set()

    for item in matched:
        matched_tokens.update(
            part.strip()
            for part in str(item).split(" + ")
        )

    return sum(
        1 for ingredient in user_ingredients
        if ingredient in matched_tokens
    )


# ==========================================
# FOOD CLASSIFICATION
# ==========================================

DESSERT_KEYWORDS = [
    "dessert", "cake", "brownie", "cookie", "cookies",
    "biscuit", "ice cream", "kulfi", "pudding", "mousse",
    "pastry", "pie", "tart", "fudge", "candy", "chocolate",
    "cheesecake", "cupcake", "muffin", "doughnut", "donut",
    "ladoo", "laddu", "halwa", "kheer", "payasam", "barfi",
    "jalebi", "gulab jamun", "rasgulla", "shrikhand",
    "basundi", "custard", "sweet dish", "sweet treat",
    "truffle", "tiramisu", "macaron", "meringue",
    "sorbet", "caramel", "toffee", "marshmallow"
]


def classify_recipe(recipe):
    name = str(recipe["name"]).lower()
    cuisine = str(recipe.get("cuisine", "")).lower()

    search_text = name + " " + cuisine

    for keyword in DESSERT_KEYWORDS:
        if re.search(
            r"(?<!\w)" + re.escape(keyword) + r"(?!\w)",
            search_text
        ):
            return "Dessert"

    return "Regular"


df["food_type"] = df.apply(classify_recipe, axis=1)


# ==========================================
# RECIPE NAME CLEANING
# ==========================================

def clean_recipe_name(name):
    name = re.sub(
        r"[^a-z0-9\s]",
        "",
        str(name).casefold()
    )

    return re.sub(r"\s+", " ", name).strip()


# ==========================================
# RECIPE RANKING
# ==========================================

def rank_recipes(
    indices,
    matched_counts,
    missing_counts,
    coverage_scores,
    utilization_scores,
    similarity_scores,
    cooking_times
):
    return sorted(
        indices,
        key=lambda idx: (
            -matched_counts[idx],
            missing_counts[idx],
            -utilization_scores[idx],
            -coverage_scores[idx],
            cooking_times[idx],
            -similarity_scores[idx]
        )
    )


# ==========================================
# FINAL RECOMMENDATION ENGINE
# ==========================================

def recommend_recipes(
    user_ingredients,
    top_n=5,
    max_minutes=None,
    food_type="All"
):

    # INPUT VALIDATION

    if isinstance(user_ingredients, str):
        user_ingredients = user_ingredients.split(",")

    if not isinstance(user_ingredients, (list, tuple, set)):
        print("Enter ingredients as a list or comma-separated text.")
        return None

    try:
        top_n = min(int(top_n), 5)

        if top_n <= 0:
            raise ValueError

    except (TypeError, ValueError):
        print("top_n must be a positive number.")
        return None

    if max_minutes is not None:
        try:
            max_minutes = float(max_minutes)

            if max_minutes <= 0:
                raise ValueError

        except (TypeError, ValueError):
            print("Invalid cooking time.")
            return None

    if food_type not in ["All", "Regular", "Dessert"]:
        print("Invalid food category.")
        return None

    user_ingredients = get_core_ingredients(user_ingredients)

    if not user_ingredients:
        print("Please enter at least one main ingredient.")
        return None

    print("\nYour ingredients:", ", ".join(sorted(user_ingredients)))

    # TF-IDF SIMILARITY

    user_vector = tfidf.transform([
        " ".join(sorted(user_ingredients))
    ])

    similarity_scores = cosine_similarity(
        user_vector,
        tfidf_matrix
    ).flatten()

    # PREPARE RECIPE INGREDIENTS

    recipe_core_sets = []
    matched_lists = []
    missing_lists = []

    matched_counts = []
    missing_counts = []
    user_match_counts = []
    coverage_scores = []
    utilization_scores = []

    for ingredients in df["normalized_ingredients"]:

        recipe_core = get_core_ingredients(ingredients)
        recipe_core_sets.append(recipe_core)

        matched, missing = match_recipe_ingredients(
            user_ingredients,
            recipe_core
        )

        matched_lists.append(matched)
        missing_lists.append(missing)

        matched_counts.append(len(matched))
        missing_counts.append(len(missing))

        user_matches = count_user_ingredient_matches(
            user_ingredients,
            matched
        )

        user_match_counts.append(user_matches)

        coverage_scores.append(
            len(matched) / len(recipe_core)
            if recipe_core else 0
        )

        utilization_scores.append(
            user_matches / len(user_ingredients)
        )

    matched_counts = np.asarray(matched_counts)
    missing_counts = np.asarray(missing_counts)
    user_match_counts = np.asarray(user_match_counts)
    coverage_scores = np.asarray(coverage_scores)
    utilization_scores = np.asarray(utilization_scores)

    cooking_times = df["minutes"].to_numpy(dtype=float)

    # FILTER RECIPES

    eligible = np.arange(len(df))

    if max_minutes is not None:
        eligible = eligible[
            cooking_times[eligible] <= max_minutes
        ]

    if food_type != "All":
        eligible = eligible[
            df["food_type"].to_numpy()[eligible] == food_type
        ]

    if len(eligible) == 0:
        print("\nNo recipes available with these filters.")
        return None

    # EXACT MATCHES: ALL USER INGREDIENTS MUST BE PRESENT

    exact_indices = [
        idx for idx in eligible
        if user_match_counts[idx] == len(user_ingredients)
    ]

    exact_ranked = rank_recipes(
        exact_indices,
        matched_counts,
        missing_counts,
        coverage_scores,
        utilization_scores,
        similarity_scores,
        cooking_times
    )

    # Keep the best exact match first.
    # Remaining slots are reserved for ingredient-based recipes.

    selected_indices = exact_ranked[:1]
    selected_levels = ["Exact Match"] * len(selected_indices)

    seen_names = {
        clean_recipe_name(df.iloc[idx]["name"])
        for idx in selected_indices
    }

    # INGREDIENT-BASED RECIPES

    ingredient_buckets = {}

    for ingredient in sorted(user_ingredients):

        bucket = []

        for idx in eligible:

            if idx in selected_indices:
                continue

            if ingredient not in recipe_core_sets[idx]:
                continue

            name = clean_recipe_name(df.iloc[idx]["name"])

            if not name or name in seen_names:
                continue

            bucket.append(idx)

        ingredient_buckets[ingredient] = rank_recipes(
            bucket,
            matched_counts,
            missing_counts,
            coverage_scores,
            utilization_scores,
            similarity_scores,
            cooking_times
        )

    # ADD RECIPES IN TURN:
    # For paneer + spinach, this gives paneer-based and
    # spinach-based recipes a chance to appear in the results.

    bucket_positions = {
        ingredient: 0 for ingredient in ingredient_buckets
    }

    while len(selected_indices) < top_n:

        added_recipe = False

        for ingredient in sorted(ingredient_buckets):

            if len(selected_indices) >= top_n:
                break

            bucket = ingredient_buckets[ingredient]
            position = bucket_positions[ingredient]

            while position < len(bucket):

                idx = bucket[position]
                position += 1

                name = clean_recipe_name(df.iloc[idx]["name"])

                if not name or name in seen_names:
                    continue

                selected_indices.append(idx)
                seen_names.add(name)

                selected_levels.append(
                    f"{ingredient.title()} Based"
                )

                added_recipe = True
                break

            bucket_positions[ingredient] = position

        if not added_recipe:
            break

    if not selected_indices:
        print("\nNo matching recipes found.")
        print("Try different ingredients or increase cooking time.")
        return None

    # BUILD RESULTS

    results = df.iloc[selected_indices].copy()

    results["recommendation_level"] = selected_levels
    results["matched_count"] = matched_counts[selected_indices]
    results["missing_count"] = missing_counts[selected_indices]
    results["user_match_count"] = user_match_counts[selected_indices]
    results["coverage_score"] = coverage_scores[selected_indices]
    results["utilization_score"] = utilization_scores[selected_indices]
    results["similarity_score"] = similarity_scores[selected_indices]

    results["matched_ingredients"] = [
        matched_lists[idx] for idx in selected_indices
    ]

    results["missing_ingredients"] = [
        missing_lists[idx] for idx in selected_indices
    ]

    # DISPLAY NUMBERED RECIPES ONLY
    # No category headings.

    print("\nRECOMMENDED RECIPES")
    print("=" * 60)

    print(
        "Pantry staples excluded:",
        ", ".join(sorted(PANTRY_STAPLES))
    )

    for number, idx in enumerate(selected_indices, start=1):

        recipe = df.iloc[idx]

        print(f"\nRecipe: {number}. {recipe['name']}")

        print(
            "Cooking time:",
            recipe["minutes"],
            "minutes"
        )

        print(
            "Matched ingredients:",
            matched_lists[idx]
        )

        print(
            "Missing ingredients:",
            missing_lists[idx]
        )

        print(
            "Similarity:",
            round(similarity_scores[idx], 3)
        )

        print("Food type:", recipe["food_type"])
        print("Source:", recipe.get("source", "N/A"))

        print("\nComplete Ingredients:")

        for ingredient in recipe["ingredients"]:
            print("-", ingredient)

        print("\nCooking Instructions:")

        for step_number, step in enumerate(
            recipe["steps"],
            start=1
        ):
            print(f"{step_number}. {step}")

        print("\n" + "-" * 60)

    print("\nTOTAL RECOMMENDATIONS:", len(results))

    return results


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    recommend_recipes(
        ["palak", "paneer"],
        top_n=5,
        max_minutes=90,
        food_type="Regular"
    )