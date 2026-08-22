import streamlit as st
import time
from google import genai
from PIL import Image
from gtts import gTTS
import io

# ---- Setup ----
st.set_page_config(page_title="CropDoctorAI", page_icon="leaf", layout="centered")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# ---- Styling (Light Theme) ----
st.markdown("""
<style>
.stApp {
    background: linear-gradient(160deg, #f4f9f4 0%, #e8f5e9 50%, #dcedc8 100%);
}
h1 {
    color: #1b5e20 !important;
    text-align: center;
    font-weight: 800;
}
.subtitle {
    text-align: center;
    color: #388e3c;
    font-size: 16px;
    margin-bottom: 25px;
}
[data-testid="stFileUploader"] {
    background-color: #ffffff;
    border: 2px dashed #66bb6a;
    border-radius: 15px;
    padding: 20px;
}
[data-testid="stFileUploader"] label {
    color: #1b5e20 !important;
    font-weight: 600;
}
[data-testid="stFileUploaderDropzone"] {
    background-color: #ffffff !important;
}
[data-testid="stFileUploaderDropzone"] span,
[data-testid="stFileUploaderDropzone"] small,
[data-testid="stFileUploaderDropzone"] p {
    color: #333333 !important;
}
[data-testid="stCameraInput"] {
    background-color: #ffffff;
    border: 2px dashed #66bb6a;
    border-radius: 15px;
    padding: 15px;
}
[data-testid="stCameraInput"] label {
    color: #1b5e20 !important;
    font-weight: 600;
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
    background-color: #ffffff;
    color: #1b2a1f;
    border-radius: 15px;
    padding: 25px;
    margin-top: 20px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.12);
    border: 1px solid #c8e6c9;
}
img {
    border-radius: 15px;
}
[data-testid="stSidebar"] {
    background-color: #e8f5e9;
}
[data-testid="stSidebar"] * {
    color: #1b5e20 !important;
}
.footer-text {
    text-align: center;
    color: #558b2f;
    font-size: 13px;
    margin-top: 40px;
}
[data-testid="stAlertContainer"] {
    background-color: #ffffff !important;
    border: 1px solid #66bb6a !important;
    border-radius: 12px !important;
}
[data-testid="stAlertContainer"] p {
    color: #1b5e20 !important;
    font-weight: 600;
}
.stSelectbox label {
    color: #1b5e20 !important;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# ---- Language code mapping for speech ----
LANG_CODES = {
    "English": "en",
    "Gujarati": "gu",
    "Hindi": "hi",
    "Marathi": "mr",
    "Tamil": "ta",
    "Telugu": "te",
    "Bengali": "bn",
    "Kannada": "kn",
    "Punjabi": "pa",
}

def text_to_speech(text, lang_code):
    tts = gTTS(text=text, lang=lang_code, slow=False)
    audio_bytes = io.BytesIO()
    tts.write_to_fp(audio_bytes)
    audio_bytes.seek(0)
    return audio_bytes

# ---- Session state for history ----
if "history" not in st.session_state:
    st.session_state.history = []

# ---- Sidebar ----
with st.sidebar:
    st.header("How to use")
    st.write("1. Select crop type")
    st.write("2. Upload a photo OR take one with camera")
    st.write("3. Click Diagnose")
    st.write("4. Read or listen to the results")
    st.markdown("---")

    st.subheader("Past Diagnoses")
    if st.session_state.history:
        for i, h in enumerate(reversed(st.session_state.history)):
            st.write(f"{len(st.session_state.history)-i}. {h[:60]}...")
    else:
        st.write("No history yet.")

    st.markdown("---")
    st.write("Built for farmers, by students")

# ---- Header ----
st.title("CropDoctorAI")
st.markdown('<p class="subtitle">Upload a leaf photo and get instant AI-powered disease diagnosis and treatment advice</p>', unsafe_allow_html=True)

# ---- Crop type & Language selection ----
col1, col2 = st.columns(2)
with col1:
    crop_type = st.selectbox("Select crop type", ["Tomato", "Potato", "Wheat", "Cotton", "Rice", "Other"])
with col2:
    lang = st.selectbox("Response language", list(LANG_CODES.keys()))

# ---- Image Source: Upload or Camera ----
st.markdown("#### Choose how to add your leaf image")
tab1, tab2 = st.tabs(["Upload Photo", "Take Photo"])

image_source = None
with tab1:
    uploaded_file = st.file_uploader("Upload a leaf image", type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        image_source = uploaded_file

with tab2:
    camera_image = st.camera_input("Take a leaf photo")
    if camera_image is not None:
        image_source = camera_image

if image_source is not None:
    image = Image.open(image_source)
    st.image(image, caption="Selected Leaf", use_container_width=True)

    if st.button("Diagnose Disease"):
        with st.spinner("Analyzing your crop..."):
            prompt = f"""You are an expert agricultural plant pathologist.
This is a {crop_type} leaf image. Look at it and:
1. Identify if the plant has a disease (or if it's healthy).
2. Name the disease (if any).
3. Give the likely cause.
4. Suggest simple, practical treatment steps a farmer can follow.
5. Suggest preventive measures for the future.

Keep the answer clear, simple, and farmer-friendly. Use headings and bullet points.
Respond in {lang} language."""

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
                result_text = response.text
                first_part = result_text.lower()[:300]
                if "unhealthy" in first_part or "disease" in first_part:
                     st.warning("Disease detected - see details below")
                else:
                 st.success("Plant looks healthy!")
                st.markdown(f'<div class="result-card">{result_text}</div>', unsafe_allow_html=True)

                # ---- Speaker / Listen option ----
                st.markdown("#### Listen to this report")
                try:
                    lang_code = LANG_CODES.get(lang, "en")
                    audio_data = text_to_speech(result_text, lang_code)
                    st.audio(audio_data, format="audio/mp3")
                except Exception as e:
                    st.info("Audio not available for this language right now.")

                st.session_state.history.append(f"[{crop_type}] {result_text}")

                st.download_button(
                    label="Download Report",
                    data=result_text,
                    file_name="diagnosis_report.txt",
                    mime="text/plain"
                )
else:
    st.info("Upload a leaf image or take a photo to get started.")

# ---- Footer ----
st.markdown('<p class="footer-text">CropDoctorAI 2026 - Built with care for farmers</p>', unsafe_allow_html=True)