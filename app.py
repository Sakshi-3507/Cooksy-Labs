
import streamlit as st
import sys
import os
import html
from contextlib import redirect_stdout
from io import StringIO

from PIL import Image


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Cooksy Labs | Smart Cooking",
    page_icon="🍛",
    layout="wide"
)


# =====================================================
# IMPORT PROJECT MODULES
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UTILS_DIR = os.path.join(BASE_DIR, "utils")

if UTILS_DIR not in sys.path:
    sys.path.insert(0, UTILS_DIR)

from recommender import recommend_recipes
from ingredient_scanner import detect_ingredients


# =====================================================
# SESSION STATE
# =====================================================

if "ingredients_input" not in st.session_state:
    st.session_state["ingredients_input"] = ""

if "recommendations" not in st.session_state:
    st.session_state["recommendations"] = None

if "scan_message" not in st.session_state:
    st.session_state["scan_message"] = ""


# =====================================================
# HTML RENDER HELPER
# =====================================================

def render_html(content):
    cleaned_html = "\n".join(
        line.lstrip() for line in content.splitlines()
    )

    st.markdown(
        cleaned_html,
        unsafe_allow_html=True
    )


# =====================================================
# PAGE DESIGN CSS
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700;800&display=swap');

:root {
    --bg: #0B120E;
    --panel: #17251C;
    --gold: #D9B978;
    --cream: #F5F0E6;
    --muted: #AAB8AC;
}

html, body, [class*="css"] {
    font-family: 'Manrope', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 10% 5%, #1b3828 0%, transparent 35%),
        radial-gradient(ellipse at 90% 80%, #17291e 0%, transparent 30%),
        var(--bg);
    color: var(--cream);
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: var(--cream) !important;
}

p, label {
    color: var(--cream);
}

.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 15px 5px 25px;
    border-bottom: 1px solid rgba(217,185,120,.2);
    margin-bottom: 35px;
}

.logo {
    font-family: 'Playfair Display', serif;
    font-size: 25px;
    font-weight: 800;
    color: var(--gold);
}

.nav-text {
    color: #C4CEC5;
    font-size: 13px;
    letter-spacing: 1px;
}

.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(125deg, #203B2B, #101D15, #243C2D);
    background-size: 200% 200%;
    animation: gradientMove 12s ease infinite, fadeUp .8s ease both;
    border: 1px solid rgba(217,185,120,.4);
    border-radius: 25px;
    padding: 55px 45px;
    margin-bottom: 40px;
    box-shadow: 0 18px 55px rgba(0,0,0,.2);
}

.hero-tag {
    color: var(--gold);
    font-size: 12px;
    letter-spacing: 4px;
    font-weight: 800;
}

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(38px, 5vw, 58px);
    font-weight: 800;
    color: #F0D49D;
    margin: 20px 0 12px;
}

.hero-description {
    color: #D5DED5;
    font-size: 16px;
    line-height: 1.9;
    max-width: 650px;
}

.hero-highlight {
    color: var(--gold);
    font-weight: 700;
}

.section-heading {
    font-family: 'Playfair Display', serif;
    font-size: 30px;
    font-weight: 700;
    color: var(--cream);
    margin-bottom: 8px;
}

.sub-heading {
    color: var(--muted);
    font-size: 14px;
    margin-bottom: 22px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(25,42,31,.75);
    border: 1px solid rgba(217,185,120,.3);
    border-radius: 20px;
    padding: 20px;
    transition: border-color .3s ease, box-shadow .3s ease;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(217,185,120,.65);
    box-shadow: 0 8px 30px rgba(0,0,0,.18);
}

div[data-testid="stTextInput"] input {
    background: #202F25 !important;
    color: white !important;
    border: 1px solid #455D49 !important;
    border-radius: 12px !important;
    min-height: 48px;
}

div[data-testid="stTextInput"] input:focus {
    border-color: var(--gold) !important;
    box-shadow: 0 0 0 3px rgba(217,185,120,.12) !important;
}

div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
div[data-testid="stNumberInput"] input {
    background: #202F25 !important;
    color: white !important;
    border: 1px solid #455D49 !important;
    border-radius: 12px !important;
    min-height: 48px;
}

div[data-testid="stFileUploader"] {
    background: rgba(25,42,31,.6);
    border: 1px dashed #A98D5D;
    border-radius: 14px;
    padding: 14px;
}

div.stButton > button {
    background: linear-gradient(110deg, #D9B978, #E8D09A);
    color: #142019;
    border: none;
    border-radius: 12px;
    font-weight: 800;
    min-height: 50px;
    letter-spacing: .5px;
    transition: all .25s ease;
    box-shadow: 0 5px 18px rgba(217,185,120,.12);
}

div.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 9px 25px rgba(217,185,120,.3);
    background: #F0D49D;
    color: #101713;
}

.recipe-card {
    background: linear-gradient(140deg, #1B2B21, #142019);
    border: 1px solid #354D3B;
    border-radius: 19px;
    padding: 25px;
    margin: 18px 0 8px;
    animation: fadeUp .6s ease both;
    transition: transform .3s ease, border-color .3s ease,
                box-shadow .3s ease;
}

.recipe-card:hover {
    transform: translateY(-4px);
    border-color: var(--gold);
    box-shadow: 0 15px 35px rgba(0,0,0,.25);
}

.recipe-title {
    font-family: 'Playfair Display', serif;
    color: #E8CC96;
    font-size: 24px;
    font-weight: 700;
    margin-bottom: 15px;
}

.recipe-info {
    color: #D3DDD2;
    font-size: 13px;
    line-height: 2;
    overflow-wrap: anywhere;
}

.recipe-info strong {
    color: var(--gold);
}

div[data-testid="stExpander"] {
    background: #17251C;
    border: 1px solid #405442;
    border-radius: 13px;
}

.footer {
    text-align: center;
    color: #87968A;
    border-top: 1px solid #34483B;
    padding: 30px;
    margin-top: 50px;
    font-size: 13px;
    letter-spacing: 1px;
}

@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(18px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes gradientMove {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation: none !important;
        transition: none !important;
    }
}


/* CHATBOT DESIGN */

.chat-section {
    background: linear-gradient(140deg, #203B2B, #142019);
    border: 1px solid rgba(217,185,120,.4);
    border-radius: 24px;
    padding: 28px;
    margin-top: 25px;
    margin-bottom: 20px;
}

.chat-heading {
    font-family: 'Playfair Display', serif;
    font-size: 32px;
    color: #E8CC96;
    font-weight: 700;
}

.chat-description {
    color: #B9C7BA;
    font-size: 14px;
    margin-bottom: 20px;
}

div[data-testid="stChatMessage"] {
    background: rgba(32,47,37,.85);
    border: 1px solid #405442;
    border-radius: 16px;
    padding: 15px;
    margin-bottom: 12px;
}

div[data-testid="stChatInput"] {
    border: 1px solid #D9B978;
    border-radius: 15px;
}

div[data-testid="stChatInput"] textarea {
    color: #F5F0E6 !important;
}

.chat-caption {
    color: #D9B978;
    font-size: 12px;
    letter-spacing: 2px;
    font-weight: 700;
}


/* ==========================================
   COOKSY LABS - FINAL WIDGET THEME
========================================== */

/* ALL INPUT LABELS */

div[data-testid="stTextInput"] label,
div[data-testid="stSelectbox"] label,
div[data-testid="stNumberInput"] label,
div[data-testid="stFileUploader"] label {
    color: #D9B978 !important;
    font-weight: 700 !important;
}

/* TEXT INPUT */

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {
    background-color: #17251C !important;
    color: #F5F0E6 !important;
    -webkit-text-fill-color: #F5F0E6 !important;
    border: 1px solid #B99A62 !important;
    border-radius: 12px !important;
    caret-color: #D9B978 !important;
}

div[data-testid="stTextInput"] input::placeholder {
    color: #AAB8AC !important;
    -webkit-text-fill-color: #AAB8AC !important;
}

/* RECIPE AND OTHER SELECT DROPDOWNS */

div[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background-color: #17251C !important;
    border: 1px solid #B99A62 !important;
    border-radius: 12px !important;
    color: #F5F0E6 !important;
}

div[data-testid="stSelectbox"] [data-baseweb="select"] * {
    color: #F5F0E6 !important;
}

div[data-testid="stSelectbox"] svg {
    fill: #D9B978 !important;
    color: #D9B978 !important;
}

/* DROPDOWN OPTIONS */

div[data-baseweb="popover"] {
    background: #17251C !important;
    border: 1px solid #B99A62 !important;
}

div[data-baseweb="popover"] ul,
div[data-baseweb="popover"] li,
div[data-baseweb="popover"] [role="option"] {
    background: #17251C !important;
    color: #F5F0E6 !important;
}

div[data-baseweb="popover"] [role="option"]:hover {
    background: #294431 !important;
    color: #F0D49D !important;
}

/* FILE UPLOADER */

div[data-testid="stFileUploader"] {
    background: #17251C !important;
    border: 1px solid #B99A62 !important;
    border-radius: 14px !important;
    padding: 12px !important;
}

div[data-testid="stFileUploader"] section,
div[data-testid="stFileUploaderDropzone"] {
    background: #1B3023 !important;
    border: 1px dashed #B99A62 !important;
    border-radius: 12px !important;
}

div[data-testid="stFileUploader"] section * {
    color: #F5F0E6 !important;
}

div[data-testid="stFileUploader"] button {
    background: #D9B978 !important;
    color: #142019 !important;
    border: none !important;
    border-radius: 9px !important;
}

/* UPLOADED FILE DETAILS */

div[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] {
    background: #203B2B !important;
    border: 1px solid #B99A62 !important;
    border-radius: 10px !important;
}

div[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] * {
    color: #F5F0E6 !important;
}

/* NUMBER INPUT CONTROLS */

div[data-testid="stNumberInput"] > div {
    background: #17251C !important;
    border-radius: 12px !important;
}

div[data-testid="stNumberInput"] button {
    background: #203B2B !important;
    color: #D9B978 !important;
    border-color: #B99A62 !important;
}

/* RECIPE EXPANDERS */

div[data-testid="stExpander"] {
    background: #17251C !important;
    border: 1px solid #B99A62 !important;
    border-radius: 13px !important;
}

div[data-testid="stExpander"] summary {
    background: #17251C !important;
    color: #F5F0E6 !important;
}

div[data-testid="stExpander"] summary span {
    color: #F5F0E6 !important;
}

div[data-testid="stExpander"] svg {
    color: #D9B978 !important;
    fill: #D9B978 !important;
}

/* INFO / SUCCESS / WARNING BOXES */

div[data-testid="stAlert"] {
    background: #1B3023 !important;
    border: 1px solid #B99A62 !important;
    border-radius: 13px !important;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span {
    color: #F5F0E6 !important;
}

/* CAPTIONS */

div[data-testid="stCaptionContainer"] p {
    color: #AAB8AC !important;
}

/* ALL WIDGET FOCUS BORDERS */

div[data-baseweb="select"]:focus-within,
div[data-testid="stTextInput"] input:focus,
div[data-testid="stNumberInput"] input:focus {
    border-color: #D9B978 !important;
    box-shadow: 0 0 0 2px rgba(217,185,120,.15) !important;
}



</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
/* Upar wala header */
header[data-testid="stHeader"] {
    background: transparent !important;
}

/* Niche wala chat input area */
[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {
    background: #0c130f !important;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# COOKSY LABS CUSTOM SIDEBAR
# ==========================================

st.markdown("""
<style>

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102219, #09140E);
    border-right: 1px solid rgba(217,185,120,.3);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 25px;
}

.sidebar-brand {
    text-align: center;
    padding: 15px 5px 28px;
    border-bottom: 1px solid rgba(217,185,120,.25);
    margin-bottom: 25px;
}

.sidebar-logo {
    font-family: 'Playfair Display', serif;
    font-size: 25px;
    font-weight: 800;
    color: #E8CC96;
}

.sidebar-tagline {
    color: #AAB8AC;
    font-size: 10px;
    letter-spacing: 2px;
    margin-top: 8px;
}

.sidebar-label {
    color: #D9B978;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin: 15px 0 12px;
}

[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] {
    background: #1B3023;
    border: 1px solid #354D3B;
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 12px;
    transition: all .25s ease;
}

[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"]:hover {
    background: #2A4934;
    border-color: #D9B978;
}

</style>
""", unsafe_allow_html=True)


with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-logo">🍛 Cooksy Labs</div>
        <div class="sidebar-tagline">
            SMART COOKING · LESS WASTE
        </div>
    </div>

    <div class="sidebar-label">MAIN MENU</div>
    """, unsafe_allow_html=True)

    st.page_link(
        "app.py",
        label="Cooksy Labs",
        icon="🍛",
        use_container_width=True
    )

    st.page_link(
        "pages/2_Cooksy_AI.py",
        label="Cooksy AI",
        icon="👨‍🍳",
        use_container_width=True
    )

    st.markdown("""
    <br>
    <div class="sidebar-label">YOUR SMART KITCHEN</div>
    <div style="color:#AAB8AC; font-size:12px; line-height:2;">
        Discover recipes<br>
        Reduce food waste<br>
        Cook something amazing
    </div>
    """, unsafe_allow_html=True)



# =====================================================
# NAVIGATION HEADER
# =====================================================

render_html("""
<div class="navbar">
    <div class="logo">🍛 Cooksy Labs</div>
    <div class="nav-text">SMART COOKING · LESS WASTE</div>
</div>
""")


# =====================================================
# HERO SECTION
# =====================================================

render_html("""
<div class="hero">
    <div class="hero-tag">YOUR SMART KITCHEN ASSISTANT</div>
    <div class="hero-title">Make Every Ingredient Count.</div>
    <div class="hero-description">
        Discover delicious recipes with ingredients you already have.
        <br>
        <span class="hero-highlight">
            Cook smarter. Save more. Waste less.
        </span>
    </div>
</div>
""")


# =====================================================
# SEARCH SECTION
# =====================================================

render_html("""
<div class="section-heading">What’s in your kitchen?</div>
<div class="sub-heading">
    Enter your available ingredients and let Cooksy find something delicious.
</div>
""")


# =====================================================
# INGREDIENT INPUT AND SCANNER
# =====================================================

with st.container(border=True):

    st.markdown("### 📸 Smart Ingredient Scanner")

    st.caption(
        "Upload a food image. YOLO will detect supported objects. "
        "You can edit the detected ingredients before finding recipes."
    )

    uploaded_image = st.file_uploader(
        "Upload an ingredient image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_image is not None:

        image = Image.open(uploaded_image).convert("RGB")

        st.image(
            image,
            caption="Uploaded ingredient image",
            width=300
        )

        if st.button(
            "🔍 SCAN INGREDIENTS",
            use_container_width=True
        ):

            try:

                with st.spinner("Scanning your ingredients..."):

                    detected = detect_ingredients(image)

                if detected:

                    st.session_state["ingredients_input"] = ", ".join(
                        sorted(set(
                            str(item).strip().lower()
                            for item in detected
                            if str(item).strip()
                        ))
                    )

                    st.session_state["recommendations"] = None
                    st.session_state["scan_message"] = (
                        "Ingredients detected successfully! "
                        "Review or edit the list below."
                    )

                else:

                    st.session_state["scan_message"] = (
                        "No supported objects detected. "
                        "Please enter ingredients manually."
                    )

            except Exception as error:

                st.error(f"Image scanning failed: {error}")

    if st.session_state["scan_message"]:
        st.success(st.session_state["scan_message"])

    ingredients_input = st.text_input(
        "YOUR INGREDIENTS (EDIT OR ADD ITEMS)",
        placeholder="Example: paneer, spinach, tomato",
        key="ingredients_input"
    )

    st.caption(
        "Remove incorrect detections or add any missing ingredients."
    )

    food_type = st.selectbox(
        "WHAT WOULD YOU LIKE TO COOK?",
        options=["All Recipes", "Desserts", "Regular Food"],
        index=0
    )

    max_minutes = st.number_input(
        "MAXIMUM COOKING TIME (MINUTES)",
        min_value=1,
        max_value=1440,
        value=30
    )

    find_button = st.button(
        "✦  DISCOVER RECIPES",
        use_container_width=True
    )


# =====================================================
# RECIPE DISPLAY FUNCTION
# =====================================================

def display_recipes(results):

    if results is None or results.empty:

        st.warning(
            "No recipes found for these ingredients and filters. "
            "Try adding more ingredients or increasing cooking time."
        )
        return

    render_html("""
    <div class="section-heading">Your Recipe Discoveries</div>
    <div class="sub-heading">
        Delicious ideas based on the ingredients in your kitchen.
    </div>
    """)

    st.caption(
        f"{len(results)} recipes recommended for your ingredients."
    )

    for number, (_, recipe) in enumerate(results.iterrows(), start=1):

        recipe_name = html.escape(str(recipe.get("name", "Recipe")))

        cooking_time = recipe.get("minutes", "N/A")

        matched = recipe.get("matched_ingredients", [])
        missing = recipe.get("missing_ingredients", [])

        similarity = recipe.get("similarity_score", 0)

        if not isinstance(matched, (list, tuple, set)):
            matched = []

        if not isinstance(missing, (list, tuple, set)):
            missing = []

        matched_text = html.escape(
            ", ".join(str(item) for item in matched)
            if matched else "N/A"
        )

        missing_text = html.escape(
            ", ".join(str(item) for item in missing)
            if missing else "None"
        )

        try:
            similarity_text = f"{float(similarity):.3f}"
        except (TypeError, ValueError):
            similarity_text = "N/A"

        # Individual recipe card

        render_html(f"""
        <div class="recipe-card">
            <div class="recipe-title">
                {number:02d} &nbsp; {recipe_name}
            </div>

            <div class="recipe-info">
                ⏱️ <strong>Cooking time:</strong>
                {html.escape(str(cooking_time))} minutes

                &nbsp; | &nbsp;

                ⭐ <strong>Similarity:</strong>
                {similarity_text}

                <br>

                🥗 <strong>Matched ingredients:</strong>
                {matched_text}

                <br>

                🧺 <strong>Missing ingredients:</strong>
                {missing_text}
            </div>
        </div>
        """)

        # Full recipe details

        with st.expander(f"View complete recipe: {recipe_name}"):

            st.markdown("**Complete Ingredients**")

            complete_ingredients = recipe.get("ingredients", [])

            if not isinstance(
                complete_ingredients,
                (list, tuple, set)
            ):
                complete_ingredients = []

            if complete_ingredients:

                for ingredient in complete_ingredients:
                    st.write(f"• {ingredient}")

            else:
                st.caption("Ingredients are not available.")

            st.markdown("---")
            st.markdown("**Cooking Instructions**")

            instructions = recipe.get("steps", [])

            if not isinstance(instructions, (list, tuple, set)):
                instructions = []

            if instructions:

                for step_number, step in enumerate(
                    instructions,
                    start=1
                ):
                    st.write(f"{step_number}. {step}")

            else:
                st.caption("Cooking instructions are not available.")


# =====================================================
# RECOMMENDATION ACTION
# =====================================================

if find_button:

    ingredients = [
        item.strip()
        for item in ingredients_input.split(",")
        if item.strip()
    ]

    if not ingredients:

        st.warning("Please enter at least one ingredient.")

        st.session_state["recommendations"] = None

    else:

        selected_food_type = {
            "All Recipes": "All",
            "Desserts": "Dessert",
            "Regular Food": "Regular"
        }[food_type]

        try:

            with st.spinner("Finding delicious recipes for you..."):

                # Capture console output while retaining returned DataFrame.

                captured_output = StringIO()

                with redirect_stdout(captured_output):

                    results = recommend_recipes(
                        ingredients,
                        top_n=5,
                        max_minutes=max_minutes,
                        food_type=selected_food_type
                    )

                st.session_state["recommendations"] = results

        except Exception as error:

            st.session_state["recommendations"] = None

            st.error(
                f"Recipe recommendation failed: {error}"
            )


# =====================================================
# DISPLAY RESULTS
# =====================================================

if st.session_state["recommendations"] is not None:

    display_recipes(
        st.session_state["recommendations"]
    )


# =====================================================
# FOOTER
# =====================================================

render_html("""
<div class="footer">
    <strong>COOKSY LABS</strong>
    <br><br>
    Smart Cooking. Less Waste.
    <br><br>
    Made with care by Cooksy Labs.
</div>
""")




