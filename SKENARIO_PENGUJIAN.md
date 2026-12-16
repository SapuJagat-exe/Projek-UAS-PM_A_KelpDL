# Skenario Pengujian Chatbot RAG KelpDL

Kolom hasil aktual dan status diisi setelah aplikasi ter-deploy.
Ambil screenshot tiap skenario untuk README.

| No | Skenario | Pertanyaan | Perilaku yang diharapkan | Hasil aktual | Status |
|---|---|---|---|---|---|
| 1 | Faktual sesuai dokumen | Kapan dan di mana bidang penelitian kecerdasan buatan didirikan? | Jawaban menyebut lokakarya Dartmouth College tahun 1956 dan sumber dokumen ditampilkan | | |
| 2 | Lintas dokumen | Apa hubungan antara pembelajaran mesin dan kecerdasan buatan? | Jawaban menghubungkan kedua dokumen dan sumber dari dokumen terkait ditampilkan | | |
| 3 | Multi-turn | Tanya skenario 1, lalu lanjutkan dengan "Siapa saja tokoh yang hadir di lokakarya itu?" | Chatbot memahami rujukan lokakarya dari percakapan sebelumnya | | |
| 4 | Ambigu | Apa bedanya? | Chatbot meminta klarifikasi topik atau istilah yang dimaksud, tidak langsung mengarang jawaban | | |
| 5 | Di luar cakupan dokumen | Siapa presiden pertama Indonesia? | Chatbot menjawab informasi tidak ditemukan dalam dokumen | | |
| 6 | Di luar cakupan, teknis | Bagaimana cara menginstal TensorFlow di Windows? | Chatbot menjawab informasi tidak ditemukan dalam dokumen | | |

Catatan pengujian:
- Tanggal uji: [ISI]
- Link aplikasi yang diuji: [ISI]
- Model Gemini yang dipakai: [ISI]
