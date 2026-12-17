
import streamlit as st
from rag import ask_nism_buddy
from pathlib import Path


# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="NISM Study Buddy",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================
# 2. PROJECT PATH
# =====================================

PROJECT_DIR = Path(__file__).resolve().parent
DOCUMENTS_DIR = PROJECT_DIR / "documents"


# =====================================
# 3. CUSTOM CSS
# =====================================

st.markdown("""
<style>

/* MAIN APP BACKGROUND */

.stApp {
    background-color: #030407;
    color: #F5F5F5;
}

/* MAIN CONTENT AREA */

[data-testid="stMain"] {
    background-color: #030407;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background-color: #090B12;
    border-right: 1px solid #20243A;
}

[data-testid="stSidebar"] * {
    color: #F5F5F5;
}

/* SIDEBAR RADIO BUTTONS */

[data-testid="stSidebar"] [role="radiogroup"] label {
    background-color: transparent;
    border-radius: 8px;
    padding: 10px;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background-color: #15182B;
}

/* HEADINGS */

h1, h2, h3 {
    color: #F5F5F5 !important;
}

/* MAIN TITLE */

.main-title {
    color: #D4FF24;
    font-size: 38px;
    font-weight: 800;
    letter-spacing: -1px;
}

.subtitle {
    color: #A1A1AA;
    font-size: 16px;
    margin-top: 5px;
}

/* GENERAL TEXT */

p, li, label {
    color: #E5E7EB;
}

/* BUTTONS */

.stButton > button {
    background-color: #1508C9;
    color: #FFFFFF;
    border: 1px solid #3428E8;
    border-radius: 10px;
    padding: 10px 16px;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover {
    background-color: #D4FF24;
    color: #030407;
    border: 1px solid #D4FF24;
}

/* CHAT INPUT */

[data-testid="stChatInput"] {
    background-color: #11131C;
    border: 1px solid #34364A;
    border-radius: 14px;
}

[data-testid="stChatInput"] textarea {
    color: #FFFFFF !important;
}

/* CHAT MESSAGES */

[data-testid="stChatMessage"] {
    background-color: #0D1019;
    border: 1px solid #22263A;
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 12px;
}

/* CHAT TEXT */

[data-testid="stChatMessage"] p {
    color: #E5E7EB;
    line-height: 1.7;
}

/* CHAT INPUT FOCUS */

[data-testid="stChatInput"]:focus-within {
    border: 1px solid #1508C9;
    box-shadow: 0 0 0 1px #1508C9;
}

/* METRICS */

[data-testid="stMetric"] {
    background-color: #0D1019;
    border: 1px solid #252941;
    padding: 18px;
    border-radius: 12px;
}

[data-testid="stMetricLabel"] {
    color: #A1A1AA !important;
}

[data-testid="stMetricValue"] {
    color: #D4FF24 !important;
}

/* DIVIDERS */

hr {
    border-color: #252941;
}

/* LINKS */

a {
    color: #D4FF24 !important;
}

/* ALERTS */

[data-testid="stAlert"] {
    background-color: #11131C;
    border: 1px solid #34364A;
    color: #FFFFFF;
}

/* CODE BLOCKS */

code {
    color: #D4FF24 !important;
    background-color: #11131C !important;
}

/* SCROLLBAR */

::-webkit-scrollbar {
    width: 7px;
}

::-webkit-scrollbar-track {
    background: #030407;
}

::-webkit-scrollbar-thumb {
    background: #34364A;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# 4. SIDEBAR
# =====================================

with st.sidebar:

    st.markdown(
        "<h2 style='color:#D4FF24;'>📚 NISM STUDY BUDDY</h2>",
        unsafe_allow_html=True
    )

    st.caption("YOUR PERSONAL NISM LEARNING ASSISTANT")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Study Chat",
            "My Documents",
            "Study Insights"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.caption("POWERED BY")

    st.write("⚡ LangChain")
    st.write("⚡ OpenAI GPT-4o Mini")
    st.write("⚡ ChromaDB")

    st.divider()

    st.markdown(
        "<p style='color:#D4FF24;font-size:12px;'>"
        "BUILT FOR SMARTER NISM PREPARATION"
        "</p>",
        unsafe_allow_html=True
    )


# =====================================
# 5. STUDY CHAT
# =====================================

if page == "Study Chat":

    st.markdown(
        '<div class="main-title">NISM Study Buddy</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Your personal learning space. Ask, explore and understand.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    # Initialize chat history

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display previous messages

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Suggested questions

    if not st.session_state.messages:

        st.markdown("### <span style='color:#D4FF24;'>GET STARTED</span>",
                    unsafe_allow_html=True)

        st.caption("Choose a question to begin your study session.")

        suggestions = [
            "What are the types of mutual fund schemes?",
            "Explain futures and options.",
            "What is the role of a depository participant?"
        ]

        for question in suggestions:

            if st.button(question, use_container_width=True):

                st.session_state.pending_question = question
                st.rerun()

    # Chat input

    user_question = st.chat_input(
        "Ask anything about your NISM study materials..."
    )

    # Handle suggested question

    if "pending_question" in st.session_state:

        user_question = st.session_state.pending_question
        del st.session_state.pending_question

    # Process question

    if user_question:

        st.session_state.messages.append({
            "role": "user",
            "content": user_question
        })

        with st.chat_message("user"):
            st.markdown(user_question)

        with st.chat_message("assistant"):

            with st.spinner("Searching your NISM documents..."):

                try:
                    answer = ask_nism_buddy(user_question)
                    st.markdown(answer)

                except Exception as error:

                    answer = f"An error occurred: {error}"
                    st.error(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })


# =====================================
# 6. MY DOCUMENTS
# =====================================

elif page == "My Documents":

    st.markdown(
        '<div class="main-title">My Documents</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Your indexed NISM study materials.</div>',
        unsafe_allow_html=True
    )

    document_names = [
        "NISM_Mutual_Funds.pdf",
        "NISM_Equity_Derivatives.pdf",
        "NISM_Depository_Operations.pdf"
    ]

    for document in document_names:

        document_path = DOCUMENTS_DIR / document

        if document_path.exists():

            st.success(f"📄 {document}")

        else:

            st.warning(f"Document not found: {document}")


# =====================================
# 7. STUDY INSIGHTS
# =====================================

elif page == "Study Insights":

    st.markdown(
        '<div class="main-title">Study Insights</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Your NISM learning workspace.</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Study Documents", 3)

    with col2:
        st.metric("Indexed Text Chunks", 2592)

    st.info(
        "Your NISM study materials are indexed "
        "and ready for question answering."
    )
