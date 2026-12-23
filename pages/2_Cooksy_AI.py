
import streamlit as st
import os
import sys

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Cooksy AI | Cooksy Labs",
    page_icon="👨‍🍳",
    layout="wide"
)

# ==========================================
# IMPORT CHATBOT
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UTILS_DIR = os.path.join(BASE_DIR, "utils")

if UTILS_DIR not in sys.path:
    sys.path.insert(0, UTILS_DIR)

from chatbot import get_chatbot_response


# ==========================================
# SESSION STATE
# ==========================================

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "selected_question" not in st.session_state:
    st.session_state.selected_question = None


# ==========================================
# PREMIUM DESIGN
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700;800&display=swap');

:root {
    --bg: #0B120E;
    --green: #17251C;
    --green-light: #1B3023;
    --gold: #D9B978;
    --cream: #F5F0E6;
    --muted: #AAB8AC;
}

/* GLOBAL */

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
    max-width: 1100px;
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

/* HERO */

.chat-hero {
    background: linear-gradient(125deg, #203B2B, #101D15, #294431);
    background-size: 200% 200%;
    animation: gradientMove 12s ease infinite;
    border: 1px solid rgba(217,185,120,.45);
    border-radius: 26px;
    padding: 55px 45px;
    margin-bottom: 35px;
    box-shadow: 0 18px 55px rgba(0,0,0,.25);
}

.chat-tag {
    color: #D9B978;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 4px;
}

.chat-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(38px, 5vw, 55px);
    font-weight: 800;
    color: #F0D49D;
    margin: 18px 0;
}

.chat-description {
    color: #D5DED5;
    font-size: 15px;
    line-height: 1.9;
}

.chat-highlight {
    color: #D9B978;
    font-weight: 800;
}

/* SECTION HEADINGS */

.section-heading {
    font-family: 'Playfair Display', serif;
    font-size: 27px;
    color: #F5F0E6 !important;
    margin-bottom: 8px;
}

.section-description {
    color: #AAB8AC !important;
    font-size: 13px;
    margin-bottom: 20px;
}

/* ==========================================
   LANGUAGE SELECTBOX
========================================== */

/* Main selectbox container */

div[data-testid="stSelectbox"] {
    color: #F5F0E6 !important;
}

div[data-testid="stSelectbox"] label {
    color: #D9B978 !important;
}

/* Selectbox outer box */

div[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background-color: #1B3023 !important;
    border: 1px solid #B99A62 !important;
    border-radius: 12px !important;
    color: #F5F0E6 !important;
    min-height: 48px;
}

/* Selected option text */

div[data-testid="stSelectbox"] [data-baseweb="select"] * {
    color: #F5F0E6 !important;
}

/* Dropdown arrow */

div[data-testid="stSelectbox"] [data-baseweb="select"] svg {
    fill: #D9B978 !important;
    color: #D9B978 !important;
}

/* Dropdown popup */

div[data-baseweb="popover"] {
    background: #17251C !important;
    border: 1px solid #B99A62 !important;
    border-radius: 12px !important;
}

div[data-baseweb="popover"] ul {
    background: #17251C !important;
}

div[data-baseweb="popover"] li {
    background: #17251C !important;
    color: #F5F0E6 !important;
}

div[data-baseweb="popover"] li * {
    color: #F5F0E6 !important;
}

div[data-baseweb="popover"] li:hover {
    background: #2A4934 !important;
}

div[data-baseweb="popover"] li[aria-selected="true"] {
    background: #294431 !important;
    color: #D9B978 !important;
}

/* ==========================================
   SUGGESTED QUESTION BUTTONS
========================================== */

div.stButton > button {
    background: linear-gradient(135deg, #203B2B, #17291E) !important;
    color: #F5F0E6 !important;
    border: 1px solid #B99A62 !important;
    border-radius: 14px !important;
    min-height: 75px;
    font-size: 13px;
    font-weight: 700;
    white-space: normal;
    transition: all .3s ease;
}

div.stButton > button:hover {
    background: linear-gradient(135deg, #D9B978, #E8CC96) !important;
    color: #142019 !important;
    border-color: #F0D49D !important;
    transform: translateY(-3px);
    box-shadow: 0 8px 20px rgba(217,185,120,.2);
}

/* ==========================================
   WELCOME MESSAGE
========================================== */

div[data-testid="stAlert"] {
    background: #1B3023 !important;
    border: 1px solid #B99A62 !important;
    border-radius: 14px !important;
}

div[data-testid="stAlert"] * {
    color: #F5F0E6 !important;
}

div[data-testid="stAlert"] svg {
    fill: #D9B978 !important;
    color: #D9B978 !important;
}

/* ==========================================
   CHAT MESSAGES
========================================== */

div[data-testid="stChatMessage"] {
    background: linear-gradient(135deg, #1B3023, #142019) !important;
    border: 1px solid #B99A62 !important;
    border-radius: 18px !important;
    padding: 18px !important;
    margin: 14px 0 !important;
}

div[data-testid="stChatMessage"] p,
div[data-testid="stChatMessage"] li,
div[data-testid="stChatMessage"] span,
div[data-testid="stChatMessage"] strong {
    color: #F5F0E6 !important;
}

/* ==========================================
   CHAT INPUT
========================================== */

div[data-testid="stChatInput"] {
    background: #17251C !important;
    border: 1px solid #D9B978 !important;
    border-radius: 16px !important;
}

div[data-testid="stChatInput"] > div {
    background: #17251C !important;
    border-radius: 16px !important;
}

div[data-testid="stChatInput"] textarea {
    background: #17251C !important;
    color: #F5F0E6 !important;
    -webkit-text-fill-color: #F5F0E6 !important;
    caret-color: #D9B978 !important;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #AAB8AC !important;
    -webkit-text-fill-color: #AAB8AC !important;
}

/* Send button */

div[data-testid="stChatInput"] button {
    background: #D9B978 !important;
    border: 1px solid #D9B978 !important;
    border-radius: 10px !important;
}

div[data-testid="stChatInput"] button svg {
    color: #142019 !important;
    fill: #142019 !important;
    stroke: #142019 !important;
}

div[data-testid="stChatInput"] button:hover {
    background: #F0D49D !important;
}

/* ==========================================
   FOOTER
========================================== */

.chat-footer {
    text-align: center;
    color: #87968A;
    border-top: 1px solid #34483B;
    padding: 25px 10px;
    margin-top: 45px;
    font-size: 12px;
    letter-spacing: 1px;
}

/* ==========================================
   ANIMATION
========================================== */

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

</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
header[data-testid="stHeader"],
[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {
    background: transparent !important;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# CUSTOM SIDEBAR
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

    <div style="color:#AAB8AC;font-size:12px;line-height:2;">
        Discover recipes<br>
        Reduce food waste<br>
        Cook something amazing
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# HERO SECTION
# ==========================================

st.html("""
<div class="chat-hero">

    <div class="chat-tag">
        YOUR PERSONAL AI COOKING COMPANION
    </div>

    <div class="chat-title">
        Meet Cooksy AI 
    </div>

    <div class="chat-description">
        Have a cooking question? Need recipe inspiration?
        Cooksy AI is here to help you make every ingredient count.

        <br><br>

        <span class="chat-highlight">
            Ask freely. Cook creatively. Waste less.
        </span>

        <br><br>

        English &nbsp; · &nbsp; हिंदी &nbsp; · &nbsp; ગુજરાતી
    </div>

</div>
""")


# ==========================================
# LANGUAGE SELECTION
# ==========================================

st.markdown(
    '<div class="section-heading">Choose Your Language</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">Chat with Cooksy AI in your preferred language.</div>',
    unsafe_allow_html=True
)

language = st.selectbox(
    "YOUR LANGUAGE",
    ["English", "Hindi", "Gujarati"],
    key="chat_language"
)


# ==========================================
# SUGGESTED QUESTIONS
# ==========================================

st.markdown("---")

st.markdown(
    '<div class="section-heading">What would you like to cook?</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">Choose a question to start your conversation.</div>',
    unsafe_allow_html=True
)

suggestions = {
    "English": [
        "What can I cook with potatoes?",
        "Suggest a 15-minute recipe.",
        "What can I use instead of curd?"
    ],
    "Hindi": [
        "आलू से मैं क्या बना सकती हूँ?",
        "मुझे 15 मिनट की रेसिपी बताओ।",
        "दही की जगह क्या इस्तेमाल कर सकती हूँ?"
    ],
    "Gujarati": [
        "બટાકામાંથી હું શું બનાવી શકું?",
        "મને 15 મિનિટની રેસિપી જણાવો.",
        "દહીંના બદલે શું વાપરી શકું?"
    ]
}

columns = st.columns(3)

for index, question in enumerate(suggestions[language]):

    with columns[index]:

        if st.button(
            question,
            key=f"suggestion_{language}_{index}",
            use_container_width=True
        ):
            st.session_state.selected_question = question


# ==========================================
# CHAT HISTORY
# ==========================================

st.markdown("---")

st.markdown(
    '<div class="section-heading">Your Conversation</div>',
    unsafe_allow_html=True
)

if not st.session_state.chat_history:

    st.info(
        "Welcome to Cooksy AI! Choose a suggested question "
        "or type your own cooking question below."
    )


for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ==========================================
# CHAT INPUT
# ==========================================

user_message = st.chat_input(
    "Ask Cooksy AI anything about cooking..."
)

if st.session_state.selected_question:

    user_message = st.session_state.selected_question
    st.session_state.selected_question = None


# ==========================================
# GEMINI RESPONSE
# ==========================================

if user_message:

    previous_messages = st.session_state.chat_history.copy()

    st.session_state.chat_history.append({
        "role": "user",
        "content": user_message
    })

    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):

        with st.spinner("Cooksy AI is preparing something delicious..."):

            answer = get_chatbot_response(
                user_message,
                language,
                previous_messages
            )

        st.markdown(answer)

    st.session_state.chat_history.append({
        "role": "assistant",
        "content": answer
    })


# ==========================================
# CLEAR CHAT
# ==========================================

if st.session_state.chat_history:

    st.markdown("---")

    if st.button("🗑️ Clear Conversation"):

        st.session_state.chat_history = []
        st.rerun()


# ==========================================
# FOOTER
# ==========================================

st.markdown("""
<div class="chat-footer">
    <strong>COOKSY AI</strong>
    <br><br>
    Smart Cooking. Less Waste.
    <br><br>
    Made with care by Cooksy Labs.
</div>
""", unsafe_allow_html=True)
