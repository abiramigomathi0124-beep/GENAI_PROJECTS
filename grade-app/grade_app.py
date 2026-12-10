import streamlit as st

st.set_page_config(page_title="Student Grade Manager", page_icon="🎓", layout="wide")

# Clean modern Google Fonts + high-contrast pastel & coral theme
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

    /* Base page & typography */
    .stApp {
        background: linear-gradient(160deg, #fff9f7 0%, #fdf3f0 50%, #f4f7fb 100%);
        color: #1e2430;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    h1, h2, h3, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
        color: #1a202c !important;
        letter-spacing: -0.02em;
    }

    p, label, .stCaption, .stMarkdown {
        color: #262e3d !important;
    }

    /* Form card styling */
    [data-testid="stForm"] {
        background-color: #ffffff;
        border: 1.5px solid #ffd6cc;
        border-radius: 18px;
        padding: 1.4rem 1.6rem;
        box-shadow: 0 8px 24px rgba(240, 113, 103, 0.08);
    }

    /* Input labels & fields */
    [data-testid="stWidgetLabel"] p {
        color: #1e2430 !important;
        font-weight: 600 !important;
        font-size: 0.92rem !important;
    }

    .stTextInput input, .stNumberInput input {
        background-color: #fffbfa !important;
        color: #1a202c !important;
        border: 1.5px solid #f3c6bc !important;
        border-radius: 10px !important;
        font-family: 'Inter', sans-serif !important;
    }

    .stTextInput input:focus, .stNumberInput input:focus {
        border-color: #ff6b57 !important;
        box-shadow: 0 0 0 2px rgba(255, 107, 87, 0.18) !important;
    }

    /* Coral submit button */
    .stFormSubmitButton button {
        background: linear-gradient(90deg, #ff6b57 0%, #ff8573 100%) !important;
        color: #ffffff !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.65rem 1.2rem !important;
        box-shadow: 0 4px 14px rgba(255, 107, 87, 0.28) !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }

    .stFormSubmitButton button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 18px rgba(255, 107, 87, 0.36) !important;
        color: #ffffff !important;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1.5px solid #ffe0d8;
        border-radius: 14px;
        padding: 0.9rem 1rem;
        box-shadow: 0 4px 12px rgba(30, 36, 48, 0.04);
    }

    [data-testid="stMetricLabel"] p {
        color: #4a5568 !important;
        font-weight: 600 !important;
    }

    [data-testid="stMetricValue"] {
        color: #d9483b !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
    }

    /* Table readability */
    [data-testid="stTable"] table {
        background-color: #ffffff !important;
        color: #1a202c !important;
        border-radius: 12px !important;
        overflow: hidden !important;
    }

    [data-testid="stTable"] th {
        background-color: #ffe8e2 !important;
        color: #7c2d24 !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
    }

    [data-testid="stTable"] td {
        color: #1e2430 !important;
        border-bottom: 1px solid #f5ebe8 !important;
    }

    /* Grade summary pills */
    .grade-pill {
        padding: 14px 16px;
        border-radius: 14px;
        text-align: center;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 1.02rem;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.05);
        border: 1.5px solid rgba(0, 0, 0, 0.06);
    }

    .grade-pill .grade-count {
        display: block;
        font-size: 1.35rem;
        font-weight: 800;
        margin-top: 2px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# 1. Session state storage (supports duplicate student names)
if "students" not in st.session_state:
    st.session_state.students = []

if "last_added" not in st.session_state:
    st.session_state.last_added = None


# 2. Grading logic (90-100: A, 80-89: B, 70-79: C, 60-69: D, Below 60: E)
def get_grade(avg_mark):
    if avg_mark >= 90:
        return "A"
    elif avg_mark >= 80:
        return "B"
    elif avg_mark >= 70:
        return "C"
    elif avg_mark >= 60:
        return "D"
    else:
        return "E"


def get_result(marks_list):
    return "Pass" if all(m >= 35 for m in marks_list) else "Fail"


st.title("🌸 Coral Grade Studio")
st.caption(
    "Add marks for Tamil, English, Science, Mathematics, and Social Science to see live grades and class insights."
)

# 3. Student Input Form
with st.form("add_student_form", clear_on_submit=True):
    st.subheader("📝 Add Student Record")
    name = st.text_input("Student Name", placeholder="Enter student name...")

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        tamil = st.number_input("Tamil", min_value=0, max_value=100, value=75, step=1)
    with col2:
        english = st.number_input("English", min_value=0, max_value=100, value=75, step=1)
    with col3:
        science = st.number_input("Science", min_value=0, max_value=100, value=75, step=1)
    with col4:
        maths = st.number_input("Mathematics", min_value=0, max_value=100, value=75, step=1)
    with col5:
        social = st.number_input("Social Science", min_value=0, max_value=100, value=75, step=1)

    submitted = st.form_submit_button("✨ Calculate Grade", use_container_width=True)

    if submitted:
        clean_name = name.strip()
        if not clean_name:
            st.warning("⚠️ Please enter a student name before calculating.")
        else:
            subject_marks = [tamil, english, science, maths, social]
            total = sum(subject_marks)
            average = round(total / 5, 2)
            grade = get_grade(average)
            result = get_result(subject_marks)

            record = {
                "Name": clean_name,
                "Tamil": tamil,
                "English": english,
                "Science": science,
                "Mathematics": maths,
                "Social Science": social,
                "Total": total,
                "Average": average,
                "Grade": grade,
                "Result": f"✅ {result}" if result == "Pass" else f"❌ {result}",
                "_raw_result": result,
            }
            st.session_state.students.append(record)
            st.session_state.last_added = record

# 4. Instant Feedback for the Latest Calculated Student
if st.session_state.last_added:
    latest = st.session_state.last_added
    st.subheader("🎯 Student Result")
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Student", latest["Name"])
    r2.metric("Total Marks", f"{latest['Total']} / 500")
    r3.metric("Average", f"{latest['Average']}%")
    r4.metric("Grade & Status", f"Grade {latest['Grade']} • {latest['_raw_result']}")

st.divider()

# 5. Class Report, Class Overview, and Pastel Grade Summary Pills
if st.session_state.students:
    st.subheader("📋 Class Report")

    display_rows = [
        {k: v for k, v in s.items() if k != "_raw_result"}
        for s in st.session_state.students
    ]
    st.table(display_rows)

    st.subheader("📊 Class Overview")
    total_students = len(st.session_state.students)
    class_avg = round(
        sum(s["Average"] for s in st.session_state.students) / total_students, 2
    )
    topper_record = max(st.session_state.students, key=lambda s: s["Total"])
    passed_count = sum(
        1 for s in st.session_state.students if s["_raw_result"] == "Pass"
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("👩‍🎓 Total Students", total_students)
    m2.metric("📈 Class Average", f"{class_avg}%")
    m3.metric("🏆 Topper", f"{topper_record['Name']} ({topper_record['Total']})")
    m4.metric("🎉 Passed", f"{passed_count} / {total_students}")

    st.subheader("🏷️ Grade Summary")
    grade_pills = [
        ("A", "🌟", "#d8f3dc", "#1b4332"),  # Pastel mint
        ("B", "💎", "#dbeafe", "#1e3a8a"),  # Pastel sky blue
        ("C", "🌼", "#fef3c7", "#78350f"),  # Pastel butter yellow
        ("D", "🍑", "#ffe5d9", "#7c2d12"),  # Pastel peach/coral
        ("E", "🌷", "#fce7f3", "#831843"),  # Pastel rose
    ]

    g_cols = st.columns(5)
    for col, (g_letter, emoji, bg_color, text_color) in zip(g_cols, grade_pills):
        count = sum(1 for s in st.session_state.students if s["Grade"] == g_letter)
        col.markdown(
            f"""
            <div class="grade-pill" style="background-color: {bg_color}; color: {text_color};">
                <span>{emoji} Grade {g_letter}</span>
                <span class="grade-count">{count}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    if st.button("🗑️ Clear All Records"):
        st.session_state.students = []
        st.session_state.last_added = None
        st.rerun()
else:
    st.info("👆 Enter a student's marks above and click **Calculate Grade** to generate the class report.")