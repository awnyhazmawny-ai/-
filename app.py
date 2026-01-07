import os
import shutil
import sys

# Check for required libraries
try:
    import streamlit as st
    import yt_dlp
except ImportError as e:
    print(f"Error: Library {e.name} is missing.")
    print("Please run: pip install streamlit yt-dlp")
    sys.exit(1)

# ---------------- Streamlit Configuration ----------------
st.set_page_config(page_title="YouTube Downloader", layout="centered")

# Safety check for correct execution mode
if not st.runtime.exists():
    st.error("Execution Error! You must run this file using 'streamlit run'.")
    st.code("streamlit run youtube_downloader.py")
    st.stop()

# ---------------- UI Styling & Instructions ----------------
st.markdown(
    """
    <div style="text-align: right; direction: rtl; background-color: #f9f9f9; padding: 15px; border-radius: 10px; border-right: 5px solid #ff0000;">
        <strong>طريقة التشغيل:</strong> تأكد من فتح التيرمينال في مجلد المشروع وتشغيل الأمر <code>streamlit run youtube_downloader.py</code>
    </div>
    """, 
    unsafe_allow_html=True
)

# ---------------- Download Logic ----------------
def download_video(link, target_folder):
    # Check for FFmpeg - Very important for combining video and audio
    ffmpeg_path = shutil.which("ffmpeg")
    if not ffmpeg_path:
        return None, "خطأ: برنامج FFmpeg غير مكتشف! اليوتيوب بيفصل الفيديو عن الصوت في الجودات العالية، ومن غير FFmpeg هينزل صوت بس أو جودة ضعيفة جداً. لازم تسطبه وتضيفه للـ PATH."

    try:
        # Resolve path
        abs_path = os.path.abspath(target_folder)
        if not os.path.exists(abs_path):
            os.makedirs(abs_path)

        # Updated options for better compatibility
        ydl_opts = {
            # 'bestvideo+bestaudio/best' is the most robust format selector
            'format': 'bestvideo+bestaudio/best',
            'outtmpl': f'{abs_path}/%(title)s.%(ext)s',
            'merge_output_format': 'mp4', # Force merging into mp4
            'quiet': True,
            'no_warnings': True,
            'nocheckcertificate': True,
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            # Post-processors to ensure merging happens
            'postprocessors': [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4',
            }],
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Extract info and download
            info = ydl.extract_info(link, download=True)
            return info.get('title'), abs_path

    except Exception as e:
        return None, str(e)

# ---------------- User Interface ----------------
st.title("محمل اليوتيوب الاحترافي (حل مشكلة الصوت فقط)")
st.write("الآن سيتم دمج الفيديو والصوت بأعلى جودة متاحة")
st.write("---")

# Input Fields
video_url = st.text_input("1. رابط الفيديو:", placeholder="https://www.youtube.com/watch?v=...")

# Default path
default_path = os.path.join(os.getcwd(), "downloads")
custom_path = st.text_input("2. مسار حفظ الفيديو (المجلد):", value=default_path)

if st.button("بدء التحميل"):
    if not video_url.strip():
        st.warning("دخل الرابط يا رجولة!")
    else:
        status = st.empty()
        status.info("جاري فحص الروابط ودمج الملفات... قد يستغرق دمج الجودات العالية ثواني إضافية.")
        
        with st.spinner("يتم الآن التحميل والدمج..."):
            title, result = download_video(video_url, custom_path)

        if title:
            status.success(f"تم التحميل بنجاح: {title}")
            st.success(f"تم الحفظ في: `{result}`")
            st.balloons()
        else:
            status.error(f"حدث خطأ: {result}")
            if "ffmpeg" in result.lower():
                st.warning("نصيحة: تأكد من تحميل FFmpeg وضبطه في الـ Environment Variables بجهازك.")

st.markdown("---")
st.caption("تطوير جيميناي - تم تحديث محرك الدمج")
