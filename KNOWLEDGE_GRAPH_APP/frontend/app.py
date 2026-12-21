import os
import streamlit as st
import requests

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Farmer Scheme Assistant",
    page_icon="🌱",
    layout="centered"
)

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# ==================================================
# 2. CUSTOM CSS
# ==================================================

st.markdown(
    """
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;500;600;700;800&family=Lato:wght@400;700&family=Noto+Sans+Tamil:wght@400;500;600;700&display=swap');

    :root {
        --pistachio: #BDDA9F;
        --ink: #141414;
        --raspberry: #E9145E;
        --white: #FFFFFF;
        --soft-pink: #FCE5ED;
    }

    .stApp {
        background-color: var(--pistachio);
        color: var(--ink);
        font-family: 'Lato', 'Noto Sans Tamil', sans-serif;
    }

    .block-container {
        max-width: 850px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3, h4 {
        font-family: 'Nunito Sans', 'Noto Sans Tamil', sans-serif !important;
        color: var(--ink) !important;
        font-weight: 800 !important;
    }

    p, li, label {
        font-family: 'Lato', 'Noto Sans Tamil', sans-serif !important;
        color: var(--ink);
        line-height: 1.7;
    }

    /* Header */

    .main-header {
        text-align: center;
        padding: 20px 10px;
    }

    .main-header h1 {
        font-size: 34px;
        margin-bottom: 5px;
    }

    .main-header p {
        font-size: 16px;
        color: #333333;
    }

    /* Welcome card */

    .welcome-card {
        background-color: #FFFFFF;
        padding: 25px;
        border-radius: 18px;
        margin-top: 15px;
        margin-bottom: 22px;
        text-align: center;
    }

    .welcome-card h3 {
        margin-bottom: 8px;
    }

    /* Question card */

    .question-card {
        background-color: #FCE5ED;
        border-left: 5px solid #E9145E;
        padding: 16px 20px;
        border-radius: 12px;
        margin-top: 18px;
        margin-bottom: 12px;
    }

    /* Input field */

    .stTextInput input {
        background-color: #FFFFFF !important;
        color: #141414 !important;
        border: 1px solid #141414 !important;
        border-radius: 12px !important;
        min-height: 48px;
        font-family: 'Lato', 'Noto Sans Tamil', sans-serif !important;
    }

    .stTextInput input::placeholder {
        color: #666666 !important;
        opacity: 1 !important;
    }

    /* Send and Clear buttons */

    [data-testid="stFormSubmitButton"] button {
        background-color: #E9145E !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        min-height: 46px;
        font-family: 'Nunito Sans', 'Noto Sans Tamil', sans-serif !important;
        font-weight: 800 !important;
    }

    [data-testid="stFormSubmitButton"] button p,
    [data-testid="stFormSubmitButton"] button span,
    [data-testid="stFormSubmitButton"] button div {
        color: #FFFFFF !important;
    }

    [data-testid="stFormSubmitButton"] button:hover {
        background-color: #141414 !important;
        color: #FFFFFF !important;
    }

    /* Suggestion buttons */

    .stButton > button {
        background-color: #FFFFFF !important;
        color: #141414 !important;
        border: 1px solid #B89A85 !important;
        border-radius: 12px !important;
        font-family: 'Lato', 'Noto Sans Tamil', sans-serif !important;
        font-weight: 600 !important;
    }

    .stButton > button:hover {
        background-color: #E9145E !important;
        color: #FFFFFF !important;
        border-color: #E9145E !important;
    }

    /* Official details */

    [data-testid="stExpander"] {
        background-color: #FFFFFF;
        border-radius: 12px;
        border: 1px solid #E4D5CC;
    }

    [data-testid="stExpander"] summary {
        color: #141414 !important;
        font-family: 'Nunito Sans', sans-serif !important;
        font-weight: 700 !important;
    }

    /* Section labels */

    .section-label {
        color: #141414 !important;
        font-family: 'Nunito Sans', sans-serif !important;
        font-size: 17px;
        font-weight: 800;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==================================================
# 3. API CONNECTION
# ==================================================

def send_chat_message(question):

    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={"question": question},
            timeout=60
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as error:
        st.error(f"Unable to connect to the backend: {error}")
        return None


# ==================================================
# 4. OFFICIAL DETAILS DISPLAY
# ==================================================

def display_official_details(details):

    if not details:
        st.info("No official scheme details available.")
        return

    # Convert dictionary into a list
    if isinstance(details, dict):
        details = [details]

    if isinstance(details, list):

        for index, scheme in enumerate(details):

            if not isinstance(scheme, dict):
                st.write(scheme)
                continue

            if len(details) > 1:
                st.markdown(f"### Scheme {index + 1}")

            for key, value in scheme.items():

                st.markdown(
                    f"**{key.replace('_', ' ').title()}**"
                )

                if isinstance(value, list):

                    for item in value:

                        if isinstance(item, dict):
                            for item_key, item_value in item.items():
                                st.write(
                                    f"• {item_key.replace('_', ' ').title()}: {item_value}"
                                )
                        else:
                            st.write(f"• {item}")

                elif isinstance(value, dict):

                    for item_key, item_value in value.items():
                        st.write(
                            f"• {item_key.replace('_', ' ').title()}: {item_value}"
                        )

                else:
                    st.write(value)

    else:
        st.write(details)


# ==================================================
# 5. HEADER
# ==================================================

st.markdown(
    """
    <div class="main-header">
        <h1>🌱 Farmer Scheme Assistant</h1>
        <p>Your guide to Tamil Nadu government schemes</p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==================================================
# 6. SESSION STATE
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ==================================================
# 7. WELCOME SCREEN
# ==================================================

if not st.session_state.messages:

    st.markdown(
        """
        <div class="welcome-card">
            <h3>Vanakkam! Welcome, Farmer 👋</h3>
            <p>
                Have questions about government schemes?
                I can help you find information from
                the available scheme database.
            </p>
            <p>
                Ask me in Tamil, English or Tanglish.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Try asking")

    suggestions = [
        "I am a maize farmer in Coimbatore. What schemes are available?",
        "What is the funding pattern of this scheme?",
        "Are women farmers given any preference?",
        "நான் சேலத்தில் மக்காச்சோளம் பயிரிடுகிறேன். என்ன திட்டம் உள்ளது?"
    ]

    for index, suggestion in enumerate(suggestions):

        if st.button(
            suggestion,
            key=f"suggestion_{index}",
            use_container_width=True
        ):

            st.session_state.pending_question = suggestion
            st.rerun()


# ==================================================
# 8. CHAT HISTORY
# ==================================================

for message in st.session_state.messages:

    # Farmer question

    st.markdown(
        '<p class="section-label">YOU ASKED</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="question-card">{message["question"]}</div>',
        unsafe_allow_html=True
    )

    # Assistant answer

    st.markdown(
        '<p class="section-label">🌱 FARMER ASSISTANT</p>',
        unsafe_allow_html=True
    )

    # Render answer as normal Markdown
    st.markdown(message["answer"])

    # Official details

    details = message.get("official_details")

    if details:

        with st.expander("📄 View Official Scheme Details"):
            display_official_details(details)


# ==================================================
# 9. QUESTION INPUT
# ==================================================

st.markdown("---")

st.markdown(
    '<p class="section-label">Ask your question</p>',
    unsafe_allow_html=True
)

with st.form("farmer_question_form", clear_on_submit=True):

    question = st.text_input(
        "Your question",
        placeholder="Type your question in Tamil or English...",
        label_visibility="collapsed"
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        submitted = st.form_submit_button(
            "Send ➜",
            use_container_width=True
        )

    with col2:
        clear_chat = st.form_submit_button(
            "Clear Chat",
            use_container_width=True
        )


# ==================================================
# 10. CLEAR CHAT
# ==================================================

if clear_chat:

    st.session_state.messages = []
    st.session_state.pending_question = None

    st.rerun()


# ==================================================
# 11. PROCESS QUESTION
# ==================================================

pending_question = st.session_state.pending_question

if submitted and question.strip():
    pending_question = question.strip()

if pending_question:

    st.session_state.pending_question = None

    with st.spinner("Searching the scheme database..."):

        result = send_chat_message(pending_question)

    if result:

        answer = result.get(
            "answer",
            "Sorry, no answer was returned."
        )

        official_details = result.get(
            "official_details",
            []
        )

        st.session_state.messages.append({

            "question": pending_question,

            "answer": answer,

            "official_details": official_details

        })

        st.rerun()


# ==================================================
# 12. FOOTER
# ==================================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; padding:10px;">
        <p style="font-weight:700;">
            🌱 Farmer Scheme Assistant
        </p>
        <p style="font-size:12px;">
            Tamil Nadu Government Scheme Knowledge Graph
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
