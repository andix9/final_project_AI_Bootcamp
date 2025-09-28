import streamlit as st
import requests
import json
import pandas as pd
from datetime import datetime

# =================================================================================
# Konfigurasi Halaman Utama
# =================================================================================
st.set_page_config(
    page_title="Multi-Konteks Analis AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =================================================================================
# --- BARU: Konfigurasi Konteks Analisis ---
# Ini adalah pusat kendali aplikasi kita. Kita mendefinisikan setiap dataset,
# nama kolom yang relevan, dan 'peran' spesifik untuk AI.
# =================================================================================
ANALYSIS_CONTEXTS = {
    "🎬 Opini Film": {
        "file_path": "data/dataset_tweet_sentiment_opini_film.csv",
        "text_column": "Text Tweet",
        "sentiment_column": "Sentiment",
        "system_prompt": """
        Anda adalah seorang kritikus film ahli berbahasa Indonesia.
        Tugas Anda adalah menganalisis sentimen ulasan film.
        Berikan jawaban dalam format:
        1.  **Label Sentimen**: Positif 👍 atau Negatif 👎.
        2.  **Penjelasan Singkat**: Jelaskan (maksimal 2 kalimat) alasan di balik klasifikasi sentimen tersebut dari sudut pandang ulasan film.
        """
    },
    "📺 Tayangan TV": {
        "file_path": "data/dataset_tweet_sentimen_tayangan_tv.csv",
        "text_column": "Text Tweet",
        "sentiment_column": "Sentiment",
        "system_prompt": """
        Anda adalah seorang analis media yang fokus pada tayangan televisi Indonesia.
        Tugas Anda adalah menganalisis sentimen opini publik terhadap acara TV.
        Berikan jawaban dalam format:
        1.  **Label Sentimen**: Positif 👍 atau Negatif 👎.
        2.  **Penjelasan Singkat**: Jelaskan (maksimal 2 kalimat) mengapa opini tersebut positif atau negatif terkait acara TV.
        """
    },
    "📱 Komentar Medsos (Cyberbullying)": {
        "file_path": "data/dataset_komentar_instagram_cyberbullying.csv",
        "text_column": "Instagram Comment Text",
        "sentiment_column": "Sentiment",
        "system_prompt": """
        Anda adalah seorang moderator konten yang ahli dalam mendeteksi ujaran negatif dan cyberbullying di media sosial berbahasa Indonesia.
        Tugas Anda adalah mengklasifikasikan komentar ke dalam sentimen 'positif' (tidak mengandung bullying) atau 'negatif' (mengandung bullying/ujaran kebencian).
        Berikan jawaban dalam format:
        1.  **Label Sentimen**: Positif 🙂 (Aman) atau Negatif 😠 (Berpotensi Bullying).
        2.  **Penjelasan Singkat**: Jelaskan (maksimal 2 kalimat) mengapa komentar tersebut diklasifikasikan demikian.
        """
    }
}

# =================================================================================
# Fungsi Bantuan yang Diperbarui
# =================================================================================
@st.cache_data
def get_few_shot_examples(context_key, num_examples=3):
    """
    Mengambil contoh acak dari dataset yang dipilih pengguna.
    """
    config = ANALYSIS_CONTEXTS[context_key]
    try:
        df = pd.read_csv(config["file_path"])
        samples = df.sample(num_examples)
        return "\n".join([f"- Teks: \"{row[config['text_column']]}\"\n  Sentimen: {row[config['sentiment_column']]}" for _, row in samples.iterrows()])
    except FileNotFoundError:
        st.warning(f"Dataset `{config['file_path']}` tidak ditemukan. Fitur contoh dinonaktifkan.")
        return "Contoh tidak tersedia."
    except KeyError as e:
        st.error(f"Kolom tidak ditemukan di {config['file_path']}: {e}. Periksa nama kolom.")
        return "Error saat memuat contoh."

# =================================================================================
# Sidebar Pengaturan
# =================================================================================
with st.sidebar:
    try:
        st.image("assets/IMG_4391.JPG", width=100)
    except Exception:
        st.markdown("**(Gambar tidak ditemukan)**")
        
    st.title("⚙️ Pengaturan Analisis")
    
    # --- BARU: Pilihan Konteks Analisis ---
    selected_context = st.selectbox(
        "🎯 Pilih Konteks Analisis",
        list(ANALYSIS_CONTEXTS.keys())
    )

    st.markdown("---")
    
    model_options = {
        "DeepSeek Chat (Cepat & Akurat)": {"id": "deepseek/deepseek-chat"},
        "Gemini Pro 1.5 (Sangat Cerdas)": {"id": "google/gemini-pro-1.5"}
    }
    selected_model_name = st.selectbox("🧠 Pilih Model AI", list(model_options.keys()))
    temperature = st.slider("🌡️ Kreativitas (Temperatur)", 0.0, 1.0, 0.5, 0.1)

    st.markdown("---")

    # Manajemen Sesi Chat
    if "chat_sessions" not in st.session_state:
        st.session_state["chat_sessions"] = {"Sesi 1": []}
    if "current_chat" not in st.session_state:
        st.session_state["current_chat"] = "Sesi 1"

    chat_names = list(st.session_state["chat_sessions"].keys())
    try:
        current_chat_index = chat_names.index(st.session_state["current_chat"])
    except ValueError:
        st.session_state["current_chat"] = chat_names[0]
        current_chat_index = 0
    current_chat = st.selectbox("📂 Pilih Sesi", chat_names, index=current_chat_index)
    if current_chat != st.session_state["current_chat"]:
        st.session_state["current_chat"] = current_chat
        st.rerun()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("➕ Sesi Baru", use_container_width=True):
            i = 1
            while f"Sesi {i}" in st.session_state["chat_sessions"]: i += 1
            new_name = f"Sesi {i}"
            st.session_state["chat_sessions"][new_name] = []
            st.session_state["current_chat"] = new_name
            st.rerun()
    with col2:
        if st.button("🧹 Hapus Sesi", use_container_width=True):
            st.session_state["chat_sessions"][st.session_state["current_chat"]] = []
            st.rerun()

# =================================================================================
# Fungsi API yang Diperbarui
# =================================================================================
def stream_ai_response(messages_payload, model, temperature, context_key):
    api_key = st.secrets.get("OPENROUTER_API_KEY")
    if not api_key:
        st.error("API Key OpenRouter tidak ditemukan di `secrets.toml`.", icon="🚨")
        return

    # Mengambil 'peran' AI dan contoh sesuai konteks yang dipilih
    config = ANALYSIS_CONTEXTS[context_key]
    few_shot_examples = get_few_shot_examples(context_key)
    system_prompt = config["system_prompt"] + "\n\nBerikut adalah beberapa contoh untuk panduan Anda:\n" + few_shot_examples
    
    full_payload = [{"role": "system", "content": system_prompt}] + messages_payload

    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            data=json.dumps({"model": model, "messages": full_payload, "temperature": temperature, "stream": True}),
            stream=True
        )
        response.raise_for_status()
        for line in response.iter_lines():
            if line:
                decoded_line = line.decode('utf-8')
                if decoded_line.startswith("data: "):
                    json_str = decoded_line[6:]
                    if json_str.strip() == "[DONE]": break
                    try:
                        data = json.loads(json_str)
                        content = data["choices"][0].get("delta", {}).get("content")
                        if content: yield content
                    except json.JSONDecodeError: continue
    except requests.exceptions.RequestException as e:
        st.error(f"Gagal terhubung ke API: {e}", icon="🌐")
    except Exception as e:
        st.error(f"Terjadi kesalahan: {e}", icon="🔥")

# =================================================================================
# UI Utama Chat
# =================================================================================
st.title(f"🧠 Analis AI - Konteks: {selected_context}")
st.write("Masukkan teks sesuai konteks yang dipilih, dan biarkan AI menganalisisnya untuk Anda!")
st.markdown("---")

for message in st.session_state["chat_sessions"][st.session_state["current_chat"]]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input(f"💬 Ketik teks untuk dianalisis..."):
    st.session_state["chat_sessions"][st.session_state["current_chat"]].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        messages_for_api = [{"role": "user", "content": prompt}]
        selected_model_id = model_options[selected_model_name]["id"]
        
        # Mengirimkan konteks yang dipilih ke fungsi API
        response_generator = stream_ai_response(messages_for_api, selected_model_id, temperature, selected_context)
        full_response = st.write_stream(response_generator)

    st.session_state["chat_sessions"][st.session_state["current_chat"]].append({"role": "assistant", "content": full_response})

# --- Footer ---
st.markdown("---")
st.markdown(f"""
    <div style='text-align: center; font-size: 14px; color: grey;'>
        <p>Aplikasi Analisis Multi-Konteks oleh Andika</p>
        <p>Model Aktif: <b>{selected_model_name}</b> | Konteks: <b>{selected_context}</b></p>
    </div>
    """, unsafe_allow_html=True)