import streamlit as st
import time
from google import genai
from PIL import Image

# ---- Setup ----
st.set_page_config(page_title="CropDoctorAI", page_icon="🌿", layout="centered")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# ---- Styling ----
st.markdown("""
<style>
.stApp {
    background: linear-gradient(160deg, #1b2a1f 0%, #24382a 50%, #2f4a35 100%);
}
h1 {
    color: #ffffff !important;
    text-align: center;
    font-weight: 800;
}
.subtitle {
    text-align: center;
    color: #cfe8d5;
    font-size: 16px;
    margin-bottom: 25px;
}
[data-testid="stFileUploader"] {
    background-color: rgba(255,255,255,0.08);
    border: 2px dashed #66bb6a;
    border-radius: 15px;
    padding: 20px;
}
[data-testid="stFileUploader"] label {
    color: #e8f5e9 !important;
    font-weight: 600;
}
[data-testid="stFileUploaderDropzoneInstructions"] span {
    color: #cfe8d5 !important;
}
.stButton>button {
    background: linear-gradient(90deg, #43a047, #66bb6a);
    color: white;
    border-radius: 10px;
    padding: 12px 30px;
    font-weight: bold;
    border: none;
    width: 100%;
    font-size: 16px;
}
.stButton>button:hover {
    background: linear-gradient(90deg, #2e7d32, #43a047);
}
.result-card {
    background-color: rgba(255,255,255,0.97);
    color: #1b2a1f;
    border-radius: 15px;
    padding: 25px;
    margin-top: 20px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
}
img {
    border-radius: 15px;
}
[data-testid="stSidebar"] {
    background-color: #1b2a1f;
}
[data-testid="stSidebar"] * {
    color: #e8f5e9 !important;
}
.footer-text {
    text-align: center;
    color: #cfe8d5;
    font-size: 13px;
    margin-top: 40px;
}
[data-testid="stAlertContainer"] {
    background-color: rgba(255,255,255,0.12) !important;
    border: 1px solid #66bb6a !important;
    border-radius: 12px !important;
}
[data-testid="stAlertContainer"] p {
    color: #e8f5e9 !important;
    font-weight: 600;
}
[data-testid="stFileUploaderDropzone"] {
    background-colour: #ffffff !important;
}
[data-testid="stFileUploaderDropzone"] span,
[data-testid="stFileUploaderDropzone"] small,
[data-testid="stFileUploaderDropzone"] p {
    color: #333333 !important;
}
</style>
""", unsafe_allow_html=True)

# ---- Sidebar ----
with st.sidebar:
    st.header("ℹ️ How to use")
    st.write("1. Upload a clear leaf photo")
    st.write("2. Click Diagnose")
    st.write("3. Get instant AI results")
    st.markdown("---")
    st.write("🌾 Built for farmers, by students")

# ---- Header ----
st.title("🌿 CropDoctorAI")
st.markdown('<p class="subtitle">Upload a leaf photo and get instant AI-powered disease diagnosis & treatment advice</p>', unsafe_allow_html=True)

# ---- Image Upload ----
uploaded_file = st.file_uploader("📤 Upload a leaf image", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Leaf", use_container_width=True)

    if st.button("🔍 Diagnose Disease"):
        with st.spinner("Analyzing your crop... 🌱"):
            prompt = """You are an expert agricultural plant pathologist.
Look at this leaf image and:
1. Identify if the plant has a disease (or if it's healthy).
2. Name the disease (if any).
3. Give the likely cause.
4. Suggest simple, practical treatment steps a farmer can follow.
5. Suggest preventive measures for the future.

Keep the answer clear, simple, and farmer-friendly. Use headings and bullet points."""

            max_retries = 3
            response = None
            for attempt in range(max_retries):
                try:
                    response = client.models.generate_content(
                        model="gemini-3.6-flash",
                        contents=[prompt, image],
                    )
                    break
                except Exception as e:
                    if attempt < max_retries - 1:
                        time.sleep(5)
                    else:
                        st.error("Server is busy right now. Please try again in a moment.")

            if response:
                st.markdown(f'<div class="result-card">{response.text}</div>', unsafe_allow_html=True)
else:
    st.info("👆 Upload a leaf image to get started.")

# ---- Footer ----
st.markdown('<p class="footer-text">CropDoctorAI © 2026 | Built with ❤️ for farmers 🌾</p>', unsafe_allow_html=True)