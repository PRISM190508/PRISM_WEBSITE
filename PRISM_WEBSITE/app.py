
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="PRISM | Fingerprint Visualization",
    page_icon="🔬",
    layout="wide"
)

# Website title
st.title("🔬 PRISM")
st.subheader(
    "Multi-Condition LED Fingerprint Visualization "
    "and Computer-Assisted Imaging Technology"
)

st.markdown("---")

# Sidebar navigation
st.sidebar.title("PRISM Navigation")

page = st.sidebar.radio(
    "Select a section:",
    [
        "Dashboard",
        "Image Capture",
        "Image Comparison",
        "Results"
    ]
)

# Dashboard
if page == "Dashboard":
    st.header("Research Dashboard")
    st.write(
        "Welcome to PRISM! This platform is designed "
        "to capture, analyze, and compare fingerprint "
        "images under different LED lighting conditions."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Surface Materials", "3")
    col2.metric("LED Conditions", "3")
    col3.metric("Target Images", "27")

    st.info("Select a section from the sidebar to begin.")

# Image Capture
elif page == "Image Capture":
    st.header("Fingerprint Image Capture")
    st.write("Capture fingerprint images for your research.")

# Image Comparison
elif page == "Image Comparison":
    st.header("Image Comparison")
    st.write("Compare fingerprint images under different lighting conditions.")

# Results
elif page == "Results":
    st.header("Research Results")
    st.write("View and analyze your collected research data.")



