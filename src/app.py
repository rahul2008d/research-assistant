import streamlit as st
from agents.orchestrator import research_orchestrator

# Page configuration
st.set_page_config(
    page_title="Research Assistant",
    page_icon="🔬",
    layout="wide"
)

# Center main content for better readability on wide screens
_, main_col, _ = st.columns([1, 3, 1])

with main_col:
    # Title and description
    st.title("🔬 AI Research Assistant")
    st.markdown("""
    Ask questions about research papers, trends, and academic topics.
    The assistant searches arXiv and major academic web sources to provide concise, source-backed answers.
    """)

    # Example queries
    with st.expander("💡 Example Queries"):
        st.markdown("""
        - What are the latest trends in transformer models on arXiv?
        - Find papers about diffusion models in computer vision
        - Compare BERT and GPT architectures
        - What are the research gaps in federated learning?
        - Analyze recent papers on quantum computing
        """)

    # Main query input + submit (Enter enabled)
    with st.form("search_form", clear_on_submit=False):
        query = st.text_input(
            "Enter your research question:",
            placeholder="e.g., What are the latest developments in large language models?"
        )
        _, button_col, _ = st.columns([1, 2, 1])
        with button_col:
            search_button = st.form_submit_button("🔍 Search", use_container_width=True, type="primary")

    # Process query
    if search_button:
        if query.strip():
            with st.spinner("🤔 Analyzing your question and searching research sources..."):
                try:
                    response = research_orchestrator(query)

                    st.success("✅ Search complete!")
                    st.divider()

                    # Display response
                    st.markdown("### 📝 Response")
                    with st.container():
                        st.markdown(response)

                except Exception as e:
                    st.error(f"❌ An error occurred: {str(e)}")
                    st.info("Please check your API keys and try again.")
        else:
            st.warning("⚠️ Please enter a research question.")


# Footer (always visible)
_, footer_col, _ = st.columns([1, 3, 1])
with footer_col:
    st.divider()
    st.caption("Powered by Strands AI Agents | Author: [Rahul Datta](https://www.linkedin.com/in/rahul2008d/)") 