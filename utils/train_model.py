
import pandas as pd
import ast
import joblib
import os

from sklearn.feature_extraction.text import TfidfVectorizer


print("Loading master dataset...")

df = pd.read_csv("data/master_recipes.csv")


# ==========================================
# SAFE INGREDIENT PARSER
# ==========================================

def safe_parse(value):

    if isinstance(value, list):
        return value

    try:
        result = ast.literal_eval(str(value))

        if isinstance(result, list):
            return result

        return []

    except (ValueError, SyntaxError, TypeError):
        return []


df["normalized_ingredients"] = (
    df["normalized_ingredients"].apply(safe_parse)
)


# ==========================================
# CLEAN INGREDIENT TEXT
# ==========================================

df["ingredient_text"] = df[
    "normalized_ingredients"
].apply(
    lambda ingredients: " ".join(ingredients)
)


# ==========================================
# VALIDATE DATASET
# ==========================================

required_columns = [
    "id",
    "name",
    "minutes",
    "normalized_ingredients",
    "ingredient_count",
    "ingredients",
    "steps",
    "cuisine",
    "source",
    "servings"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:

    raise ValueError(
        f"Missing columns: {missing_columns}"
    )

if df.empty:
    raise ValueError("Master dataset is empty!")

if df["ingredient_text"].str.strip().eq("").any():

    raise ValueError(
        "Some recipes have empty ingredient text."
    )


# ==========================================
# PREPARE RECOMMENDER DATASET
# ==========================================

df = df[
    required_columns + ["ingredient_text"]
].copy()

df = df.reset_index(drop=True)

print("Total recipes:", len(df))


# ==========================================
# TRAIN TF-IDF MODEL
# ==========================================

print("\nTraining TF-IDF model...")

tfidf = TfidfVectorizer(
    max_features=10000,
    min_df=1,
    stop_words=None,
    lowercase=True,
    ngram_range=(1, 2)
)

tfidf_matrix = tfidf.fit_transform(
    df["ingredient_text"]
)


# ==========================================
# SAVE FILES
# ==========================================

os.makedirs("data", exist_ok=True)
os.makedirs("models", exist_ok=True)

df.to_csv(
    "data/recommender_recipes.csv",
    index=False
)

joblib.dump(
    tfidf,
    "models/tfidf_vectorizer.pkl"
)

joblib.dump(
    tfidf_matrix,
    "models/tfidf_matrix.pkl"
)


# ==========================================
# VERIFY SAVED FILES
# ==========================================

saved_df = pd.read_csv(
    "data/recommender_recipes.csv"
)

saved_vectorizer = joblib.load(
    "models/tfidf_vectorizer.pkl"
)

saved_matrix = joblib.load(
    "models/tfidf_matrix.pkl"
)

assert len(saved_df) == saved_matrix.shape[0]

assert len(saved_df) == len(df)

assert saved_matrix.shape[1] == len(
    saved_vectorizer.vocabulary_
)


# ==========================================
# FINAL REPORT
# ==========================================

print("\nMODEL TRAINING COMPLETED!")
print("=" * 45)

print("Total recipes:", len(df))

print(
    "TF-IDF matrix shape:",
    tfidf_matrix.shape
)

print(
    "Vocabulary size:",
    len(tfidf.vocabulary_)
)

print("\nSource distribution:")

print(df["source"].value_counts())

print("\nSaved files:")
print("- data/recommender_recipes.csv")
print("- models/tfidf_vectorizer.pkl")
print("- models/tfidf_matrix.pkl")

print("\nAll recommender files updated successfully!")
