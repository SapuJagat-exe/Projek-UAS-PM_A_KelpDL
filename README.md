# Chatbot RAG Kecerdasan Buatan dan Pembelajaran Mendalam

Projek UAS Pembelajaran Mendalam Gasal 2026/2027, Kelas A, Kelompok KelpDL.
Pendekatan Retrieval-Augmented Generation (RAG) dengan aplikasi chatbot Streamlit.

## Anggota Kelompok

| Nama | NPM | Tugas |
|---|---|---|
| Donalea Agnes Putri Ony Tari | 240712773 | Orang 1, data dan evaluasi |
| Putu Bagus Susila Dinata Pranoto | 240712772 | Orang 2, pipeline RAG |
| Nathanael Kahisa Wojtyla | 240712817 | Orang 3, aplikasi dan deployment |

## Deskripsi

Chatbot menjawab pertanyaan berbahasa Indonesia berdasarkan korpus 5 artikel
Wikipedia Indonesia, yaitu kecerdasan buatan, pembelajaran mesin,
pembelajaran mendalam, jaringan saraf tiruan, dan model bahasa besar.
Setiap jawaban disertai sumber dokumen yang digunakan sebagai konteks.
Pertanyaan di luar cakupan dokumen ditolak dan pertanyaan ambigu diminta
untuk diperjelas.

## Arsitektur RAG

1. Korpus PDF diekstrak dengan PyMuPDF dan dibersihkan.
2. Dokumen dipecah menjadi 263 chunk dengan chunk size 800 karakter dan overlap 150 karakter.
3. Setiap chunk diubah menjadi embedding dengan intfloat/multilingual-e5-small dan disimpan di index FAISS.
4. Pertanyaan pengguna di-embedding dan dicocokkan dengan chunk paling relevan melalui top-k similarity search.
5. Chunk hasil retrieval disusun menjadi konteks prompt.
6. LLM menyusun jawaban hanya dari konteks tersebut.
7. Jawaban ditampilkan bersama judul dokumen, tautan sumber, dan skor kemiripan.

## Model yang Dipakai

- Embedding: intfloat/multilingual-e5-small
- Vector store: FAISS, file faiss_index.bin
- Metadata dan embedding chunk: MODEL_RAG_CHAT_KelpDL.h5
- LLM pada notebook, prediksi test set, dan evaluasi: Qwen/Qwen2.5-1.5B-Instruct
- LLM pada aplikasi Streamlit: Gemini API, model diatur lewat GEMINI_MODEL di Streamlit Secrets

Perbedaan LLM aplikasi dan notebook disengaja karena Qwen 1.5B yang dimuat
lokal terlalu berat untuk Streamlit Cloud. Embedding, index FAISS, chunk,
dan pipeline retrieval yang dipakai aplikasi sama persis dengan notebook,
sehingga hasil evaluasi retrieval tetap berlaku. Hasil evaluasi grounding dan
prediksi test set di notebook berasal dari Qwen, bukan Gemini.

## Hasil Evaluasi

Test set berisi 30 pertanyaan, yaitu 21 faktual, 2 lintas dokumen,
3 ambigu, dan 4 di luar cakupan.

- Recall@1 sebesar 0,804, Recall@3 sebesar 0,957, Recall@5 sebesar 0,978, dan Recall@10 sebesar 1,000.
- Precision@3 sebesar 0,754 dan Hit bukti@3 sebesar 0,826.
- Dari 23 pertanyaan berdokumen, 17 jawaban benar, 3 sebagian, dan 3 salah.
- Pertanyaan di luar cakupan 4 dari 4 ditolak dengan benar.
- Pertanyaan ambigu 0 dari 3 meminta klarifikasi, ini keterbatasan yang dicatat di notebook.

## Cara Menjalankan di Lokal

```bash
pip install -r requirements.txt
streamlit run MainStreamlit_A_KelpDL.py
```

API key Gemini disimpan di `.streamlit/secrets.toml` untuk lokal dan di
Streamlit Secrets untuk deployment. API key tidak boleh di-commit ke repository.

Contoh isi secrets:

```toml
GEMINI_API_KEY = "isi_api_key_di_sini"
GEMINI_MODEL = "gemini-3.8-flash"
```

## Isi Repository

- Notebook_RAG_CHAT_A_KelpDL.ipynb, notebook RAG lengkap dari korpus sampai evaluasi
- MainStreamlit_A_KelpDL.py, aplikasi chatbot Streamlit
- MODEL_RAG_CHAT_KelpDL.h5, embedding dan metadata chunk
- faiss_index.bin, index FAISS
- korpus/, lima PDF korpus dan sumber.csv
- docs_clean.json, testset.json, dan predictions.json
- evaluasi_retrieval.csv dan evaluasi_grounding.csv
- Projek UAS_A_KelpDL.pdf, PDF berisi kode notebook dan kode Streamlit
- requirements.txt

## Link

- Repository GitHub: [ISI LINK]
- Dataset / korpus: [ISI LINK]
- Aplikasi Streamlit: [ISI LINK]

## Skenario Pengujian Aplikasi

[ISI: hasil dan screenshot minimal 5 skenario uji, termasuk pertanyaan
ambigu dan pertanyaan di luar cakupan dokumen. Rencana skenarionya ada di
SKENARIO_PENGUJIAN.md.]

## Fitur Aplikasi

- Chat multi-turn dengan riwayat di st.session_state. Pertanyaan lanjutan
  yang pendek digabung dengan pertanyaan pengguna sebelumnya untuk retrieval.
- Pertanyaan yang terlalu singkat atau ambigu diminta untuk diperjelas
  sebelum retrieval dijalankan.
- Konteks prompt dibatasi maksimal 1500 token seperti di notebook.
- Sumber dokumen ditampilkan di bawah setiap jawaban.

## Atribusi dan Lisensi Korpus

Korpus bersumber dari Wikipedia Bahasa Indonesia dan dilisensikan di bawah
Creative Commons Attribution-ShareAlike (CC BY-SA).
https://creativecommons.org/licenses/by-sa/4.0/deed.id

| Artikel | URL |
|---|---|
| Kecerdasan buatan | https://id.wikipedia.org/wiki/Kecerdasan_buatan |
| Pembelajaran mesin | https://id.wikipedia.org/wiki/Pembelajaran_mesin |
| Pembelajaran mendalam | https://id.wikipedia.org/wiki/Pembelajaran_mendalam |
| Jaringan saraf tiruan | https://id.wikipedia.org/wiki/Jaringan_saraf_tiruan |
| Model bahasa besar | https://id.wikipedia.org/wiki/Model_bahasa_besar |

## Keterbatasan

- Korpus tidak seimbang. Artikel Kecerdasan Buatan menyumbang 185 dari 263
  chunk, sehingga retrieval cenderung condong ke artikel tersebut.
- Pertanyaan yang sangat pendek atau ambigu ditangani dengan klarifikasi
  berbasis aturan sederhana dan prompt, belum sempurna.
- Kualitas jawaban aplikasi bergantung pada Gemini API dan kuota gratisnya.
