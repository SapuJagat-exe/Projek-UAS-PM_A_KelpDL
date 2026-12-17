# Skenario Pengujian Chatbot RAG KelpDL

Pengujian dilakukan pada aplikasi yang sudah ter-deploy. Screenshot
tiap skenario disimpan di folder `screenshot_pengujian/` dan
ditampilkan di README.

| No | Skenario | Pertanyaan | Perilaku yang diharapkan | Hasil aktual | Status |
|---|---|---|---|---|---|
| 1 | Faktual sesuai dokumen | Kapan dan di mana bidang penelitian kecerdasan buatan didirikan? | Jawaban menyebut lokakarya Dartmouth College tahun 1956 dan sumber dokumen ditampilkan | Chatbot menjawab lokakarya tahun 1956 di Dartmouth College, Hanover, New Hampshire. Tiga sumber ditampilkan dengan skor kemiripan 0,8952, 0,8841, dan 0,8815. Screenshot `uji1a_faktual.png`, `uji1b_sumber.png`, dan `uji1c_sumber.png`. | Lolos |
| 2 | Multi-turn | Sesudah skenario 1, lanjutkan dengan "Siapa saja tokoh yang mengorganisasi lokakarya itu?" | Chatbot memahami rujukan lokakarya dari percakapan sebelumnya | Chatbot menjawab John McCarthy, Minsky, Claude Shannon, dan Nathaniel Rochester. Sumber ketiga memuat kalimat bahwa mereka mengorganisasi lokakarya di Dartmouth College tahun 1956. Screenshot `uji2_multiturn.png`, `uji2a_sumber.png`, dan `uji2b_sumber.png`. | Lolos |
| 3 | Hubungan antar topik | Apa hubungan antara pembelajaran mesin dan kecerdasan buatan? | Jawaban menjelaskan hubungan kedua topik dan sumber dokumen ditampilkan | Chatbot menjawab pembelajaran mesin adalah subbidang kecerdasan buatan dan berkembang dari penelitian kecerdasan buatan. Sumber pertama adalah Pembelajaran mesin (D02 / D02-C000) dengan skor kemiripan 0,9143. Ketiga sumber berasal dari dokumen D02, sehingga skenario ini dicatat sebagai hubungan antar topik, bukan lintas dokumen. Screenshot `uji3_konseptual.png`, `uji3a_sumber_konseptual.png`, dan `uji3b_sumber_konseptual.png`. | Lolos |
| 4 | Ambigu | Apa bedanya? | Chatbot meminta klarifikasi topik atau istilah yang dimaksud, tidak langsung mengarang jawaban | Sesudah riwayat chat dihapus, chatbot meminta klarifikasi mengenai topik atau istilah yang dimaksud. Screenshot `uji4_ambigu.png`. | Lolos |
| 5 | Di luar cakupan dokumen | Siapa presiden pertama Indonesia? | Chatbot menjawab informasi tidak ditemukan dalam dokumen | Chatbot menjawab, "Maaf, informasi tersebut tidak ditemukan dalam dokumen." Screenshot `uji5_luar_cakupan.png`. | Lolos |
| 6 | Di luar cakupan teknis | Bagaimana cara menginstal TensorFlow di Windows? | Chatbot menjawab informasi tidak ditemukan dalam dokumen | Chatbot menjawab, "Maaf, informasi tersebut tidak ditemukan dalam dokumen." Screenshot `uji6_luar_cakupan_teknis.png`. | Lolos |

Catatan pengujian:
- Tanggal uji: 17 Desember 2026
- Link aplikasi yang diuji: https://projek-uas-pm-a-kelpdl.streamlit.app/
- Model Gemini yang dipakai: gemini-3.8-flash

Catatan keterbatasan dari percobaan tambahan:
- Pertanyaan lanjutan "Siapa saja tokoh yang hadir di lokakarya itu?"
  menemukan sumber relevan (Kecerdasan buatan D01 / D01-C144, skor
  0,8218, menyebut Allen Newell, Herbert A. Simon, dan J. C. Shaw),
  tetapi model memilih menjawab informasi tidak ditemukan karena
  potongan dokumen tidak menulis daftar peserta secara eksplisit.
  Pertanyaan itu tidak dipakai sebagai skenario utama dan diganti
  versi "mengorganisasi" di skenario 2.
- Pada percobaan skenario 2 dan 5, panggilan Gemini sempat gagal dan
  aplikasi menampilkan jawaban cadangan berupa potongan dokumen.
  Sesudah jeda, pertanyaan yang sama dijawab normal oleh Gemini.
