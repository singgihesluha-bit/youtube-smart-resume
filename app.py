
import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
import google.generativeai as genai
import re

st.set_page_config(
    page_title="YouTube Smart Resume",
    page_icon="🎬",
    layout="centered"
)

st.title("🎬 YouTube Smart Resume")
st.subheader("Turn YouTube videos into useful summaries")

st.write("Paste a YouTube video URL below to generate a summary.")

api_key = st.secrets.get("GOOGLE_API_KEY", "")

def get_video_id(url):
    patterns = [
        r"(?:v=|youtu\.be/|embed/)([a-zA-Z0-9_-]{11})"
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def get_transcript(video_id):
    transcript = YouTubeTranscriptApi().fetch(video_id)
    return " ".join(item.text for item in transcript)

def summarize_video(transcript):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.0-flash")

    prompt = f"""
    Buatlah ringkasan video YouTube berikut dalam bahasa Indonesia.

    Susun hasilnya menjadi:
    1. Judul atau topik utama
    2. Ringkasan keseluruhan
    3. Poin-poin penting
    4. Kesimpulan
    5. Pelajaran atau tindakan yang bisa diterapkan

    Berikut transkrip video:

    {transcript}
    """

    response = model.generate_content(prompt)
    return response.text

url = st.text_input("Masukkan URL YouTube:")

if st.button("Buat Ringkasan", type="primary"):
    if not url:
        st.warning("Silakan masukkan URL YouTube terlebih dahulu.")
    elif not api_key:
        st.error("API Key belum dikonfigurasi.")
    else:
        video_id = get_video_id(url)

        if not video_id:
            st.error("URL YouTube tidak valid.")
        else:
            try:
                with st.spinner("Sedang mengambil transkrip video..."):
                    transcript = get_transcript(video_id)

                with st.spinner("Sedang membuat ringkasan..."):
                    summary = summarize_video(transcript)

                st.success("Ringkasan berhasil dibuat!")
                st.markdown(summary)

            except Exception as e:
                st.error(f"Terjadi kesalahan: {e}")
