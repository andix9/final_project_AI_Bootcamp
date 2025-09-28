# 🧠 Aplikasi Analis Sentimen Multi-Konteks dengan AI

Sebuah aplikasi web canggih yang dibangun dengan **Streamlit** untuk menganalisis sentimen dari berbagai konteks teks dalam Bahasa Indonesia. Aplikasi ini tidak menggunakan satu model tetap, melainkan memanfaatkan kekuatan model AI generalis terkemuka seperti **Google Gemini Pro 1.5** dan **DeepSeek Chat** yang diakses melalui API **OpenRouter**.

Kecerdasan aplikasi ini terletak pada kemampuannya untuk mengarahkan model-model tersebut menjadi "ahli" di bidang tertentu (seperti film, acara TV, atau cyberbullying) melalui teknik *prompt engineering* dan *few-shot learning* yang dinamis.

![Screenshot Aplikasi](https://i.imgur.com/g0t6FzX.png)
*(Anda bisa mengganti link gambar di atas dengan screenshot aplikasi Anda sendiri)*

## ✨ Fitur Unggulan

-   **Analisis Multi-Konteks**: Pengguna dapat memilih topik analisis secara dinamis melalui sidebar, seperti:
    -   🎬 Opini Film
    -   📺 Tayangan TV
    -   📱 Komentar Media Sosial (Cyberbullying)
-   **Multi-Model AI**: Kemampuan untuk beralih antara model AI canggih (DeepSeek & Gemini Pro 1.5) untuk membandingkan hasil dan performa.
-   **Prompt Engineering Canggih**: Setiap konteks memiliki "peran" atau *system prompt* yang dirancang khusus, serta diberi contoh dari dataset (`few-shot learning`) untuk meningkatkan akurasi dan relevansi jawaban.
-   **UI Interaktif & Modern**: Antarmuka percakapan yang bersih, modern, dan mudah digunakan, lengkap dengan manajemen sesi chat.
-   **Respons Streaming Real-time**: Jawaban dari AI muncul kata per kata, memberikan pengalaman pengguna yang sangat responsif dan dinamis.
-   **Manajemen Sesi**: Buat sesi analisis baru, beralih antar sesi, dan hapus histori chat dengan mudah untuk menjaga kerapian.
-   **Konfigurasi Aman**: API Key disimpan dengan aman menggunakan fitur Streamlit Secrets, tidak terekspos di dalam kode.

## 📂 Struktur Proyek

sentiment-chatbot/
├── .streamlit/
│   └── secrets.toml      # <-- File rahasia untuk API key
├── assets/
│   └── IMG_4391.JPG      # <-- Gambar untuk sidebar
├── data/
│   ├── dataset_tweet_sentiment_opini_film.csv
│   ├── dataset_tweet_sentimen_tayangan_tv.csv
│   └── dataset_komentar_instagram_cyberbullying.csv
├── streamlit_app.py      # <-- Kode utama aplikasi
├── requirements.txt      # <-- Daftar library yang dibutuhkan
└── README.md             # <-- File dokumentasi ini


## 🛠️ Panduan Instalasi & Menjalankan

### Langkah 1: Prasyarat
-   Python 3.8 atau versi lebih baru.
-   `pip` (Python package installer).

### Langkah 2: Dapatkan API Key
-   Buat akun di **[OpenRouter.ai](https://openrouter.ai)**.
-   Buka halaman **Keys** dan buat *API Key* baru. Salin key tersebut.

### Langkah 3: Siapkan Proyek
1.  Unduh atau kloning repositori ini ke komputer Anda.
2.  **Buat file rahasia**: Di dalam folder utama, buat folder baru bernama `.streamlit`. Di dalamnya, buat file baru bernama `secrets.toml`.
3.  **Simpan API Key**: Buka file `.streamlit/secrets.toml` dan tambahkan baris berikut, ganti `sk-or-v1-...` dengan key Anda:
    ```toml
    OPENROUTER_API_KEY = "sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
    ```
4.  **Siapkan Aset & Data**: Pastikan gambar Anda ada di folder `assets` dan semua file `.csv` dataset ada di folder `data`.

### Langkah 4: Instal Dependensi
Buka **Terminal** atau **Command Prompt** di dalam folder utama proyek, lalu jalankan perintah:
```bash
pip install -r requirements.txt
Langkah 5: Jalankan Aplikasi Lokal
Masih di terminal yang sama, jalankan perintah:

Bash

streamlit run streamlit_app.py
Aplikasi akan terbuka secara otomatis di browser default Anda.

🚀 Panduan Deployment (Streamlit Community Cloud)
Unggah ke GitHub: Buat repositori baru di GitHub dan unggah semua file & folder proyek Anda KECUALI folder .streamlit.

Daftar/Login ke Streamlit: Buka share.streamlit.io dan masuk dengan akun GitHub Anda.

Deploy Aplikasi Baru:

Klik New app dan pilih repositori GitHub Anda.

Pastikan Main file path mengarah ke streamlit_app.py.

Tambahkan Secret Key (Sangat Penting):

Sebelum menekan Deploy!, klik Advanced settings....

Di bagian Secrets, salin dan tempel isi dari file secrets.toml lokal Anda.

Klik Save.

Deploy: Klik tombol Deploy! dan tunggu prosesnya selesai. Aplikasi Anda akan live di internet!

🧑‍💻 Teknologi yang Digunakan
Framework: Streamlit

Bahasa: Python

Model AI API: OpenRouter

Model: Google Gemini Pro 1.5, DeepSeek Chat

Library: Requests, Pandas

Dibuat oleh Andika Sopian Samosir, September 2025.