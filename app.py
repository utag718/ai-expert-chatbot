import streamlit as st
from backend.ranking import rank_experts

# -------------------------
# Page configuration
# -------------------------
st.set_page_config(
    page_title="AI Expert Finder",
    layout="wide"
)
# -------------------------
# Background logo styling
# -------------------------
st.markdown(
    """
    <style>
    .stApp {
        background-image: url("assets/logo.png");
        background-repeat: no-repeat;
        background-position: top center;
        background-size: 300px;
    }

    .block-container {
        background-color: rgba(255, 255, 255, 0.88);
        padding: 2rem;
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# -------------------------
# Constants
# -------------------------
PAGE_SIZE = 5

# -------------------------
# Session state init
# -------------------------
if "results" not in st.session_state:
    st.session_state.results = []

if "page" not in st.session_state:
    st.session_state.page = 0

# -------------------------
# UI Header
# -------------------------
st.title("🔍 AI-Driven Expert Recommendation System")

st.markdown(
    """
    **Please enter your engineering or technical problem statement.**  
    We will suggest the most relevant experts for you.
    """
)

# -------------------------
# User Input
# -------------------------
problem_statement = st.text_area(
    label="Problem Statement",
    height=150,
    placeholder="Example: We are developing an automatic CPR machine and need expert guidance"
)

# -------------------------
# Search Button
# -------------------------
if st.button("Find Experts"):
    if problem_statement.strip():
        with st.spinner("Finding relevant experts..."):
            st.session_state.results = rank_experts(problem_statement)
            st.session_state.page = 0
    else:
        st.warning("Please enter a problem statement.")

# -------------------------
# Display Results
# -------------------------
results = st.session_state.results
page = st.session_state.page

if results:
    st.info(
        "ℹ️ **Experience Disclaimer:** Years of experience are derived using the earliest "
        "available year from an expert’s public ORCID data, including employment, education, "
        "and publication records. This is an estimated value."
    )
    total = len(results)
    start = page * PAGE_SIZE
    end = start + PAGE_SIZE
    page_results = results[start:end]

    st.markdown(f"### Showing experts {start + 1}–{min(end, total)} of {total}")

    for expert in page_results:
        with st.container():
            st.subheader(expert.get("name", "Unknown Expert"))

            experience = expert.get("years_of_experience")
            if experience is not None:
                st.markdown(f"🕒 **Experience:** {experience} years")
            else:
                st.markdown("🕒 **Experience:** Not available")


            st.markdown(f"**ORCID ID:** {expert.get('orcid_id')}")

            if expert.get("keywords"):
                st.markdown(
                    "**Areas of Expertise:** " + ", ".join(expert["keywords"])
                )

            if expert.get("affiliations"):
                st.markdown("**Affiliations:**")
                for aff in expert["affiliations"]:
                    st.markdown(f"- {aff}")

            if expert.get("education"):
                st.markdown("**Education:**")
                for edu in expert["education"]:
                    st.markdown(f"- {edu}")

            if expert.get("publications"):
                st.markdown("**Top Publications:**")
                for pub in expert["publications"][:5]:
                    year = pub.get("year", "N/A")
                    st.markdown(f"- {pub['title']} ({year})")

            st.markdown(
                f"**Relevance Score:** `{expert['similarity_score']:.3f}`"
            )

            st.divider()

    # -------------------------
    # Pagination Controls
    # -------------------------
    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        if st.button("⬅ Previous") and page > 0:
            st.session_state.page -= 1

    with col3:
        if st.button("Next ➡") and end < total:
            st.session_state.page += 1
