
import streamlit as st
import speech_recognition as sr
from pydub import AudioSegment
from streamlit_mic_recorder import mic_recorder
from io import BytesIO
from pathlib import Path

# 1. PAGE SETTINGS

st.set_page_config(
    page_title="Speech to Text Converter",
    layout="centered"
)

# 2. LANGUAGE OPTIONS

LANGUAGE_OPTIONS = {
    "English (India)": "en-IN",
    "English (US)": "en-US",
    "Hindi": "hi-IN",
    "Gujarati": "gu-IN",
    "Marathi": "mr-IN",
    "Bengali": "bn-IN",
    "Tamil": "ta-IN",
    "Telugu": "te-IN",
    "Kannada": "kn-IN",
    "Malayalam": "ml-IN",
    "Punjabi": "pa-IN",
    "Urdu": "ur-PK",
    "French": "fr-FR",
    "German": "de-DE",
    "Spanish": "es-ES"
}

# 3. THEME

st.markdown("""
<style>

.stApp {
    background-color: #E8EFE5;
}

.block-container {
    max-width: 850px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #234536 !important;
}

p, label {
    color: #234536;
}

.main-heading {
    text-align: center;
    color: #234536;
    font-size: 36px;
    font-weight: 700;
    margin-bottom: 8px;
}

.sub-heading {
    text-align: center;
    color: #2F5D50;
    font-size: 16px;
    margin-bottom: 30px;
}

[data-testid="stFileUploader"] {
    background-color: #D5E2D1;
    border: 1px dashed #789581;
    border-radius: 12px;
    padding: 15px;
}

[data-testid="stFileUploader"] section {
    background-color: #E8EFE5;
    border-radius: 8px;
}

[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #234536 !important;
    border: 2px solid #234536 !important;
    border-radius: 9px !important;
}

[data-testid="stSelectbox"] div[data-baseweb="select"] span {
    color: #234536 !important;
}

[data-testid="stTextArea"] textarea {
    background-color: #F5F8F3 !important;
    color: #234536 !important;
    border: 1px solid #2F5D50 !important;
    border-radius: 10px;
    font-size: 17px !important;
    font-weight: 700 !important;
    line-height: 1.6;
    -webkit-text-fill-color: #234536 !important;
}

.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
    background-color: #FFFFFF !important;
    color: #234536 !important;
    border: 2px solid #234536 !important;
    border-radius: 9px;
    font-weight: 700 !important;
    font-size: 15px !important;
    padding: 12px 18px;
    min-height: 45px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {
    background-color: #D5E2D1 !important;
    color: #234536 !important;
    border: 2px solid #234536 !important;
}

[data-testid="stMetric"] {
    background-color: #D5E2D1;
    border: 1px solid #A9BEAA;
    border-radius: 10px;
    padding: 12px;
}

hr {
    border-color: #A9BEAA;
}

</style>
""", unsafe_allow_html=True)

# 4. HEADER

st.markdown(
    '<h1 class="main-heading">Speech to Text Converter</h1>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="sub-heading">'
    'Convert your audio into text quickly and easily.'
    '</p>',
    unsafe_allow_html=True
)


# 5. SESSION STATE

if "converted_text" not in st.session_state:
    st.session_state.converted_text = ""

if "live_audio_bytes" not in st.session_state:
    st.session_state.live_audio_bytes = None


# 6. SPEECH TO TEXT FUNCTION

def speech_to_text(audio_bytes, file_extension, language_code):

    if file_extension.lower() == ".mp3":

        audio = AudioSegment.from_file(
            BytesIO(audio_bytes),
            format="mp3"
        )

        wav_buffer = BytesIO()

        audio.export(
            wav_buffer,
            format="wav"
        )

        wav_buffer.seek(0)

        audio_source = wav_buffer

    else:
        audio_source = BytesIO(audio_bytes)

    recognizer = sr.Recognizer()

    with sr.AudioFile(audio_source) as source:
        audio_data = recognizer.record(source)

    try:
        text = recognizer.recognize_google(
            audio_data,
            language=language_code
        )

        return text

    except sr.UnknownValueError:
        return "Could not understand the audio."

    except sr.RequestError as error:
        return f"Recognition service error: {error}"

# 7. LANGUAGE SELECTION

selected_language = st.selectbox(
    "Select Transcription Language",
    options=list(LANGUAGE_OPTIONS.keys()),
    index=0,
    help="Choose the language spoken in your audio."
)

language_code = LANGUAGE_OPTIONS[selected_language]

# 8. TWO INPUT OPTIONS

upload_tab, live_tab = st.tabs([
    "UPLOAD AUDIO",
    "LIVE VOICE RECORDING"
])

# 9. UPLOAD AUDIO

with upload_tab:

    st.subheader("Upload Your Audio")

    with st.form("audio_form"):

        uploaded_file = st.file_uploader(
            "Choose an audio file",
            type=["wav", "mp3"],
            help="Supported formats: WAV and MP3"
        )

        submitted = st.form_submit_button(
            "SUBMIT & CONVERT",
            use_container_width=True
        )

    if uploaded_file is not None:

        st.write("Selected Audio:")

        st.audio(
            uploaded_file.getvalue(),
            format=uploaded_file.type
        )

    if submitted:

        if uploaded_file is None:

            st.warning("Please select an audio file first.")

        else:

            try:

                with st.spinner(
                    f"Converting audio into {selected_language}..."
                ):

                    result = speech_to_text(
                        uploaded_file.getvalue(),
                        Path(uploaded_file.name).suffix,
                        language_code
                    )

                st.session_state.converted_text = result

            except Exception as error:

                st.error(f"Unable to process audio: {error}")

# 10. LIVE VOICE RECORDING

with live_tab:

    st.subheader("Record Your Voice")

    st.write(
        "Click Start Recording, speak into your microphone, "
        "and click Stop Recording when finished."
    )

    live_audio = mic_recorder(
        start_prompt="START RECORDING",
        stop_prompt="STOP RECORDING",
        just_once=True,
        key="live_voice_recorder",
        format="wav",
        use_container_width=True
    )

    if live_audio and live_audio.get("bytes"):

        st.session_state.live_audio_bytes = live_audio["bytes"]

    if st.session_state.live_audio_bytes:

        st.success("Voice recording completed!")

        st.audio(
            st.session_state.live_audio_bytes,
            format="audio/wav"
        )

        if st.button(
            "TRANSCRIBE LIVE RECORDING",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    f"Converting your voice into {selected_language}..."
                ):

                    result = speech_to_text(
                        st.session_state.live_audio_bytes,
                        ".wav",
                        language_code
                    )

                st.session_state.converted_text = result

            except Exception as error:

                st.error(f"Unable to process recording: {error}")

        if st.button(
            "CLEAR RECORDING",
            use_container_width=True
        ):

            st.session_state.live_audio_bytes = None
            st.rerun()

# 11. DISPLAY RESULT

if st.session_state.converted_text:

    st.divider()

    st.subheader("Converted Text")

    result = st.session_state.converted_text

    st.text_area(
        "Your transcription",
        value=result,
        height=180,
        disabled=True
    )

    word_count = len(result.split())
    character_count = len(result)

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Words", word_count)

    with col2:
        st.metric("Total Characters", character_count)

    st.download_button(
        label="DOWNLOAD TRANSCRIPT (.TXT)",
        data=result,
        file_name="converted_text.txt",
        mime="text/plain",
        use_container_width=True
    )

    if st.button(
        "CLEAR TRANSCRIPT",
        use_container_width=True
    ):

        st.session_state.converted_text = ""
        st.rerun()

# 12. FOOTER

st.divider()

st.markdown(
    """
    <p style="
        text-align:center;
        color:#2F5D50;
        font-size:13px;
    ">
        Speech to Text Converter | Powered by Python
    </p>
    """,
    unsafe_allow_html=True
)
