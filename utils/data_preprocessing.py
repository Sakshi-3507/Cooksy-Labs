import ast
import re


# ==========================================
# INGREDIENT SYNONYMS
# ==========================================

INGREDIENT_SYNONYMS = {
    # Methi
    "methi": "methi leaf",
    "methi leaves": "methi leaf",
    "fenugreek leaves": "methi leaf",
    "fresh fenugreek leaves": "methi leaf",
    "dried fenugreek leaves": "kasuri methi",

    # Peas
    "matar": "green peas",
    "vatana": "green peas",
    "pea": "green peas",
    "peas": "green peas",
    "green pea": "green peas",
    "frozen peas": "green peas",

    # Alternatives
    "lilva": "tuvar lilva",
    "tuvar lilva or green peas": "tuvar lilva or green peas",
    "green peas or tuvar lilva": "tuvar lilva or green peas",

    # Curd / Yogurt
    "sour curd": "plain yogurt",
    "sour curd whisked": "plain yogurt",
    "thick curd": "plain yogurt",
    "curd": "plain yogurt",
    "dahi": "plain yogurt",
    "yogurt": "plain yogurt",
    "yoghurt": "plain yogurt",
    "plain yoghurt": "plain yogurt",
    "plain curd": "plain yogurt",

    # Spinach
    "palak": "spinach",
    "baby spinach": "spinach",
    "fresh spinach": "spinach",
    "frozen spinach": "spinach",
    "frozen chopped spinach": "spinach",
    "fresh spinach leaf": "spinach",
    "baby spinach leaf": "spinach",
    "spinach cleaned": "spinach",

    # Paneer
    "paneer": "paneer",
    "paneer cube": "paneer",
    "paneer cubes": "paneer",
    "paneer cubed": "paneer",
    "paneer cut into cubes": "paneer",
    "paneer block": "paneer",
    "cottage cheese": "cottage cheese",

    # Fresh coriander
    "dhania": "cilantro",
    "coriander": "cilantro",
    "coriander leaf": "cilantro",
    "coriander leaves": "cilantro",
    "green coriander": "cilantro",
    "fresh coriander": "cilantro",
    "chopped coriander": "cilantro",
    "chopped fresh coriander": "cilantro",
    "fresh cilantro": "cilantro",
    "cilantro leaf": "cilantro",
    "fresh cilantro leaf": "cilantro",
    "coriander to finish": "cilantro",

    # Coriander powder and seeds
    "coriander powder": "coriander powder",
    "ground coriander": "coriander powder",
    "coriander seed": "coriander seed",
    "coriander seeds": "coriander seed",

    # Flour
    "gram flour": "besan",
    "chickpea flour": "besan",
    "chickpea flour besan": "besan",
    "all purpose flour": "maida",
    "plain flour": "maida",

    # Garlic
    "garlic clove": "garlic",
    "garlic cloves": "garlic",

    # Pastes
    "ginger garlic paste": "ginger-garlic paste",
    "ginger garlic": "ginger-garlic paste",
    "ginger-garlic": "ginger-garlic paste",

    "ginger green chilli paste": "ginger-green chilli paste",
    "ginger green chili paste": "ginger-green chilli paste",
    "ginger-green chili paste": "ginger-green chilli paste",
    "ginger-green chilli": "ginger-green chilli paste",
    "ginger-green chili": "ginger-green chilli paste",

    "ginger-garlic-green chilli paste":
        "ginger-garlic or ginger-green chilli paste",
    "ginger garlic green chilli paste":
        "ginger-garlic or ginger-green chilli paste",
    "ginger-garlic-green chili paste":
        "ginger-garlic or ginger-green chilli paste",
    "ginger garlic green chili paste":
        "ginger-garlic or ginger-green chilli paste",

    "ginger-garlic or ginger-green chilli paste":
        "ginger-garlic or ginger-green chilli paste",
    "ginger-garlic or ginger-green chili paste":
        "ginger-garlic or ginger-green chilli paste",

    # Chilli
    "green chilli": "green chili",
    "green chillies": "green chili",
    "green chilies": "green chili",
    "green chili": "green chili",
    "green chili slit": "green chili",

    # Sesame
    "white sesame": "sesame seed",
    "white sesame seed": "sesame seed",
    "white sesame seeds": "sesame seed",
    "sesame seeds": "sesame seed",

    # Kalonji alternatives
    "kalonji or white sesame seed": "kalonji or sesame seed",
    "kalonji or white sesame seeds": "kalonji or sesame seed",
    "kalonji or white sesame": "kalonji or sesame seed",
    "kalonji or sesame": "kalonji or sesame seed",
    "kalonji or sesame seed": "kalonji or sesame seed",
}


# ==========================================
# PLURAL NORMALIZATION
# ==========================================

PLURAL_WORDS = {
    "eggs": "egg",
    "tomatoes": "tomato",
    "onions": "onion",
    "potatoes": "potato",
    "carrots": "carrot",
    "apples": "apple",
    "bananas": "banana",
    "oranges": "orange",
    "peppers": "pepper",
    "beans": "bean",
    "mushrooms": "mushroom",
    "crusts": "crust",
    "shells": "shell",
    "pitas": "pita",
    "tortillas": "tortilla",
    "berries": "berry",
    "leaves": "leaf",
    "cloves": "clove",
    "seeds": "seed",
    "almonds": "almond",
    "walnuts": "walnut",
    "cashews": "cashew",
    "chilies": "chili",
    "chillies": "chili",
}


# ==========================================
# UNITS
# ==========================================

UNITS = {
    "cups", "cup", "tablespoons", "tablespoon", "tbsp",
    "teaspoons", "teaspoon", "tsp", "grams", "gram", "g",
    "kilograms", "kilogram", "kgs", "kg", "milligrams",
    "milligram", "mg", "milliliters", "milliliter", "ml",
    "liters", "liter", "litres", "litre", "ounces", "ounce",
    "oz", "pounds", "pound", "lbs", "lb", "pieces", "piece",
    "inches", "inch",
}


# ==========================================
# DESCRIPTIVE WORDS
# ==========================================

DESCRIPTIVE_WORDS = {
    "medium", "large", "small", "fresh", "whole", "finely",
    "roughly", "coarsely", "chopped", "grated", "sliced",
    "diced", "peeled", "boiled", "mashed", "crushed", "sieved",
    "deseeded", "divided", "optional", "hot", "warm", "cold",
    "approx", "approximately", "about", "pinch", "handful",
    "a", "an", "the", "whisked", "slit",
    "cleaned", "cubed", "thin",
}


# ==========================================
# PURPOSE PATTERNS
# ==========================================

PURPOSE_PATTERNS = [
    r",?\s+for\s+greasing.*$",
    r",?\s+for\s+deep\s+frying.*$",
    r",?\s+for\s+frying.*$",
    r",?\s+for\s+dusting.*$",
    r",?\s+for\s+garnish(?:ing)?.*$",
    r",?\s+to\s+garnish.*$",
    r",?\s+for\s+serving.*$",
    r",?\s+to\s+serve.*$",
    r",?\s+for\s+decoration.*$",
    r",?\s+for\s+decorating.*$",
    r",?\s+for\s+covering.*$",
    r",?\s+for\s+coating.*$",
    r",?\s+for\s+brushing.*$",
    r",?\s+for\s+topping.*$",
    r",?\s+for\s+stirring.*$",
    r",?\s+for\s+the\s+ganache.*$",
    r",?\s+for\s+the\s+frosting.*$",
    r",?\s+for\s+the\s+icing.*$",
    r",?\s+for\s+the\s+dough.*$",
    r",?\s+or\s+to\s+taste.*$",
    r",?\s+to\s+taste.*$",
    r",?\s+as\s+needed.*$",
    r",?\s+as\s+required.*$",
    r",?\s+plus\s+extra.*$",
    r",?\s+to\s+finish.*$",
]


# ==========================================
# BASIC CLEANING
# ==========================================

def _clean_text(value):
    text = str(value).lower().strip()
    text = text.replace('"', "").replace("'", "")
    text = text.replace("%", "")
    text = text.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", text)


def remove_quantity(text):
    text = re.sub(r"^\s*\d+\s+\d+\s*/\s*\d+\s*", "", text)
    text = re.sub(r"^\s*\d+\s*/\s*\d+\s*", "", text)
    text = re.sub(r"^\s*\d+(?:\.\d+)?\s*", "", text)
    return text


# ==========================================
# INGREDIENT NORMALIZATION
# ==========================================

def normalize_ingredient(ingredient):

    if ingredient is None:
        return ""

    ingredient = _clean_text(ingredient)

    if not ingredient or ingredient in {"nan", "none"}:
        return ""

    if ingredient in INGREDIENT_SYNONYMS:
        return INGREDIENT_SYNONYMS[ingredient]

    ingredient = remove_quantity(ingredient)

    ingredient = re.sub(r"\([^)]*\)", "", ingredient)

    for pattern in PURPOSE_PATTERNS:
        ingredient = re.sub(
            pattern, "", ingredient, flags=re.IGNORECASE
        )

    ingredient = re.sub(
        r"\b\d+\s*(?:to|-)\s*\d+\b", "", ingredient
    )

    ingredient = re.sub(r"\b\d+(?:\.\d+)?\b", "", ingredient)

    # Remove preparation descriptions such as:
    # paneer cut into cubes
    # paneer block cut into 8 thin triangles
    ingredient = re.sub(
        r"\bcut\s+(?:into|in)\b.*$", "", ingredient
    )

    # Remove quantity phrases
    ingredient = re.sub(
        r"\b(?:a|an)\s+pinch\s+of\s+", "", ingredient
    )
    ingredient = re.sub(r"\bpinch\s+of\s+", "", ingredient)
    ingredient = re.sub(r"\bhandful\s+of\s+", "", ingredient)

    # Remove common descriptive phrases
    ingredient = re.sub(
        r"\b(?:to\s+finish|for\s+finishing)\b", "", ingredient
    )

    ingredient = re.sub(r"\s+", " ", ingredient).strip(" ,;:.")

    if ingredient in INGREDIENT_SYNONYMS:
        return INGREDIENT_SYNONYMS[ingredient]

    words = ingredient.split()

    while words and words[0].strip(".,") in UNITS:
        words.pop(0)

    words = [
        word.strip(".,;:")
        for word in words
        if word.strip(".,;:") not in DESCRIPTIVE_WORDS
    ]

    words = [
        PLURAL_WORDS.get(word, word)
        for word in words
    ]

    ingredient = " ".join(words)

    ingredient = re.sub(r"\s+(?:and|or)$", "", ingredient)
    ingredient = re.sub(r"^(?:of|and|or)\s+", "", ingredient)

    ingredient = re.sub(
        r"\s+", " ", ingredient
    ).strip(" ,;:.-")

    return INGREDIENT_SYNONYMS.get(ingredient, ingredient)


# ==========================================
# COMPOUND INGREDIENT SPLITTING
# ==========================================

def split_compound_ingredient(ingredient):

    ingredient = _clean_text(ingredient)

    if re.search(
        r"\bcoconut\s+and\s+(?:fresh\s+)?coriander\b",
        ingredient
    ):
        return ["coconut", "cilantro"]

    # Preserve alternatives as one requirement
    if ingredient in {
        "ginger-garlic or ginger-green chilli paste",
        "tuvar lilva or green peas",
        "kalonji or sesame seed",
    }:
        return [ingredient]

    if "ginger-garlic-green" in ingredient:
        return ["ginger-garlic or ginger-green chilli paste"]

    if "ginger garlic green" in ingredient:
        return ["ginger-garlic or ginger-green chilli paste"]

    if "ginger-garlic" in ingredient or "ginger garlic" in ingredient:
        return ["ginger-garlic paste"]

    if re.search(r"\bginger[- ]green chil?li\b", ingredient):
        return ["ginger-green chilli paste"]

    return [ingredient]


# ==========================================
# CLEAN COMPLETE INGREDIENT LIST
# ==========================================

def clean_ingredient_list(ingredients):

    if isinstance(ingredients, str):

        try:
            parsed = ast.literal_eval(ingredients)

            ingredients = (
                parsed
                if isinstance(parsed, (list, tuple, set))
                else [ingredients]
            )

        except (ValueError, SyntaxError):
            ingredients = [ingredients]

    if not isinstance(ingredients, (list, tuple, set)):
        return []

    normalized = []

    for item in ingredients:

        ingredient = normalize_ingredient(item)

        if not ingredient:
            continue

        if ingredient.startswith(("for ", "to ")):
            continue

        for part in split_compound_ingredient(ingredient):

            cleaned = normalize_ingredient(part)

            if cleaned and cleaned not in normalized:
                normalized.append(cleaned)

    return normalized


# ==========================================
# TESTING
# ==========================================

if __name__ == "__main__":

    tests = [
        "curd",
        "dahi",
        "plain yogurt",
        "sour curd whisked",
        "Besan",
        "Gram Flour",
        "Chickpea Flour",
        "Garlic Cloves",
        "4 garlic cloves, finely chopped",
        "Mustard Seed",
        "Mustard Seeds",
        "Fresh Coriander",
        "coriander to finish",
        "cilantro",
        "coriander powder",
        "coriander seeds",
        "ginger-garlic paste",
        "ginger-green chilli paste",
        "ginger-garlic-green chilli paste",
        "kalonji or white sesame seed",
        "tuvar lilva or green peas",
        "potatoes",
        "green chili slit",
        "a pinch of hing",
        "of hing",
        "2 tbsp oil for the dough, plus oil to roast",
        "Grated coconut and coriander to garnish",
        "palak",
        "spinach cleaned",
        "paneer",
        "paneer cubed",
        "paneer cut into cubes",
        "paneer block cut into 8 thin triangles",
    ]

    print("\nINGREDIENT NORMALIZATION TEST")
    print("=" * 50)

    for item in tests:
        print(
            f"{item} -> "
            f"{clean_ingredient_list([item])}"
        )