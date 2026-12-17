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
- SKENARIO_PENGUJIAN.md, rincian hasil enam skenario pengujian aplikasi
- screenshot_pengujian/, screenshot hasil pengujian aplikasi
- Projek UAS PM_A_KelpDL.txt, file link GitHub, dataset atau korpus, dan Streamlit Cloud
- README.md, dokumentasi repository ini
- .gitignore, daftar file lokal yang tidak di-commit
- .streamlit/secrets.toml.example, contoh format Secrets tanpa API key asli

## Link

- Repository GitHub: https://github.com/SapuJagat-exe/Projek-UAS-PM_A_KelpDL
- Dataset / korpus: https://github.com/SapuJagat-exe/Projek-UAS-PM_A_KelpDL/tree/main/korpus
- Aplikasi Streamlit: https://projek-uas-pm-a-kelpdl.streamlit.app/

## Skenario Pengujian Aplikasi

Pengujian dilakukan pada 17 Desember 2026 di aplikasi yang sudah
ter-deploy, dengan enam skenario. Rinciannya ada di
`SKENARIO_PENGUJIAN.md`.

| No | Skenario | Pertanyaan | Hasil | Status |
|---|---|---|---|---|
| 1 | Faktual sesuai dokumen | Kapan dan di mana bidang penelitian kecerdasan buatan didirikan? | Chatbot menjawab lokakarya tahun 1956 di Dartmouth College, Hanover, New Hampshire. Tiga sumber ditampilkan dengan skor kemiripan 0,8952, 0,8841, dan 0,8815. | Lolos |
| 2 | Multi-turn | Siapa saja tokoh yang mengorganisasi lokakarya itu? | Chatbot memahami rujukan lokakarya dari pertanyaan sebelumnya dan menjawab John McCarthy, Minsky, Claude Shannon, dan Nathaniel Rochester, sesuai sumber dokumen yang ditampilkan. | Lolos |
| 3 | Hubungan antar topik | Apa hubungan antara pembelajaran mesin dan kecerdasan buatan? | Chatbot menjawab pembelajaran mesin adalah subbidang kecerdasan buatan dan berkembang dari penelitian kecerdasan buatan. Sumber pertama adalah Pembelajaran mesin (D02 / D02-C000) dengan skor kemiripan 0,9143. | Lolos |
| 4 | Ambigu | Apa bedanya? | Sesudah riwayat chat dihapus, chatbot meminta klarifikasi mengenai topik atau istilah yang dimaksud dan tidak langsung mengarang jawaban. | Lolos |
| 5 | Di luar cakupan dokumen | Siapa presiden pertama Indonesia? | Chatbot menjawab, "Maaf, informasi tersebut tidak ditemukan dalam dokumen." | Lolos |
| 6 | Di luar cakupan teknis | Bagaimana cara menginstal TensorFlow di Windows? | Chatbot menjawab, "Maaf, informasi tersebut tidak ditemukan dalam dokumen." | Lolos |

### Screenshot Pengujian

#### 1. Faktual sesuai dokumen

![Skenario 1 faktual](screenshot_pengujian/uji1a_faktual.png)
![Skenario 1 sumber dokumen bagian pertama](screenshot_pengujian/uji1b_sumber.png)
![Skenario 1 sumber dokumen bagian kedua](screenshot_pengujian/uji1c_sumber.png)

#### 2. Multi-turn

![Skenario 2 multi-turn](screenshot_pengujian/uji2_multiturn.png)
![Skenario 2 sumber dokumen bagian pertama](screenshot_pengujian/uji2a_sumber.png)
![Skenario 2 sumber dokumen bagian kedua](screenshot_pengujian/uji2b_sumber.png)

#### 3. Hubungan antar topik

![Skenario 3 hubungan antar topik](screenshot_pengujian/uji3_konseptual.png)
![Skenario 3 sumber dokumen bagian pertama](screenshot_pengujian/uji3a_sumber_konseptual.png)
![Skenario 3 sumber dokumen bagian kedua](screenshot_pengujian/uji3b_sumber_konseptual.png)

#### 4. Ambigu

![Skenario 4 ambigu](screenshot_pengujian/uji4_ambigu.png)

#### 5. Di luar cakupan dokumen

![Skenario 5 di luar cakupan dokumen](screenshot_pengujian/uji5_luar_cakupan.png)

#### 6. Di luar cakupan teknis

![Skenario 6 di luar cakupan teknis](screenshot_pengujian/uji6_luar_cakupan_teknis.png)

Keterbatasan yang ditemukan saat pengujian: pada pertanyaan lanjutan
"Siapa saja tokoh yang hadir di lokakarya itu?", retrieval menemukan
sumber relevan tetapi model memilih menolak menjawab karena daftar
peserta tidak tertulis eksplisit di potongan dokumen, sehingga
skenario multi-turn resmi memakai pertanyaan "mengorganisasi".
Aplikasi juga sempat menampilkan jawaban cadangan saat panggilan
Gemini gagal, lalu kembali normal sesudah jeda dan pertanyaan yang
sama diulang.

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
