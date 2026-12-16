import os
import re
from pathlib import Path

import faiss
import h5py
import streamlit as st
from google import genai
from google.genai import types
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent
INDEX_PATH = BASE_DIR / "faiss_index.bin"
MODEL_PATH = BASE_DIR / "MODEL_RAG_CHAT_KelpDL.h5"
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"
DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"
MAX_CONTEXT_TOKENS = 1500

CLARIFY_MESSAGE = (
    "Pertanyaanmu masih terlalu singkat atau kurang jelas, jadi aku belum "
    "bisa mencari dokumen yang tepat. Bisa dijelaskan lebih spesifik? "
    "Misalnya sebutkan topik atau istilah yang dimaksud, contoh: "
    "\"Apa perbedaan pembelajaran mesin dan pembelajaran mendalam?\""
)

STOPWORDS = {
    "apa", "itu", "ini", "dong", "jelaskan", "tolong", "gimana",
    "bagaimana", "kenapa", "mengapa", "sih", "yang", "dan", "ya", "kah",
    "dengan", "adalah", "tentang", "bisa", "boleh", "coba", "lagi",
    "kok", "nih", "deh",
}

SYSTEM_PROMPT = (
    "Kamu adalah asisten yang menjawab pertanyaan dalam bahasa Indonesia "
    "HANYA berdasarkan KONTEKS yang diberikan. "
    "Riwayat percakapan hanya boleh dipakai untuk memahami rujukan pada "
    "pertanyaan lanjutan, bukan sebagai sumber fakta. "
    "Jika jawabannya tidak ada di konteks, jawab persis: "
    "\"Maaf, informasi tersebut tidak ditemukan dalam dokumen.\" "
    "Jika pertanyaan tidak jelas atau ambigu, minta pengguna memperjelas "
    "pertanyaannya. Jawab singkat, jelas, dan jangan menambahkan informasi "
    "di luar konteks."
)

st.set_page_config(
    page_title="Chatbot RAG KelpDL",
    page_icon="💬",
    layout="centered",
)


def ambil_secret(nama, bawaan=""):
    try:
        nilai = st.secrets.get(nama, "")
    except Exception:
        nilai = ""
    return nilai or os.environ.get(nama, "") or bawaan


def decode(nilai):
    if isinstance(nilai, bytes):
        return nilai.decode("utf-8")
    return str(nilai)


@st.cache_resource(show_spinner="Memuat index FAISS dan metadata chunk...")
def muat_index_dan_chunk():
    index = faiss.read_index(str(INDEX_PATH))
    with h5py.File(MODEL_PATH, "r") as f:
        texts = [decode(x) for x in f["texts"][:]]
        chunk_ids = [decode(x) for x in f["chunk_id"][:]]
        doc_ids = [decode(x) for x in f["doc_id"][:]]
        files = [decode(x) for x in f["file"][:]]
        titles = [decode(x) for x in f["judul"][:]]
        urls = [decode(x) for x in f["url"][:]]

    chunks = []
    for i, text in enumerate(texts):
        judul = titles[i]
        if judul == "Pemelajaran dalam":
            judul = "Pembelajaran mendalam"
        chunks.append(
            {
                "text": text,
                "chunk_id": chunk_ids[i],
                "doc_id": doc_ids[i],
                "file": files[i],
                "judul": judul,
                "source": judul,
                "url": urls[i],
            }
        )
    return index, chunks


@st.cache_resource(show_spinner="Memuat model embedding...")
def muat_embedder():
    return SentenceTransformer(EMBEDDING_MODEL)


def retrieve(query, k=3):
    index, chunks = muat_index_dan_chunk()
    embedder = muat_embedder()
    vektor = embedder.encode(
        ["query: " + query], normalize_embeddings=True
    ).astype("float32")
    skor, idx = index.search(vektor, k)
    hasil = []
    for s, i in zip(skor[0], idx[0]):
        if i < 0:
            continue
        hasil.append({**chunks[int(i)], "score": float(s)})
    return hasil


def susun_konteks(hasil):
    tokenizer = muat_embedder().tokenizer
    blok, total = [], 0
    for i, h in enumerate(hasil, start=1):
        teks = f"[{i}] (Sumber: {h['judul']}) {h['text']}"
        token = tokenizer.encode(teks, add_special_tokens=False)
        if total + len(token) > MAX_CONTEXT_TOKENS:
            sisa = MAX_CONTEXT_TOKENS - total
            if sisa > 50:
                blok.append(tokenizer.decode(token[:sisa]))
            break
        blok.append(teks)
        total += len(token)
    return "\n\n".join(blok)


def perlu_klarifikasi(pertanyaan, ada_riwayat):
    kata = re.findall(r"\w+", pertanyaan.lower())
    isi = [k for k in kata if k not in STOPWORDS]
    if not isi:
        return True
    if len(kata) < 3 and not ada_riwayat:
        return True
    return False


def query_retrieval(pertanyaan, riwayat):
    if len(pertanyaan.split()) < 6:
        sebelumnya = [
            p["content"] for p in riwayat if p["role"] == "user"
        ]
        if sebelumnya:
            return sebelumnya[-1] + " " + pertanyaan
    return pertanyaan


def jawaban_cadangan(hasil):
    if not hasil:
        return "Maaf, informasi tersebut tidak ditemukan dalam dokumen."
    teratas = hasil[0]
    return (
        "Layanan LLM sedang tidak tersedia, jadi berikut potongan dokumen "
        f"paling relevan dari {teratas['judul']}:\n\n{teratas['text']}"
    )


def generate_answer(query, context, riwayat):
    api_key = ambil_secret("GEMINI_API_KEY")
    if not api_key:
        return jawaban_cadangan(context)

    riwayat_bersih = [p for p in riwayat if not p.get("clarify")]
    riwayat_teks = "\n".join(
        f"{'Pengguna' if p['role'] == 'user' else 'Asisten'}: {p['content']}"
        for p in riwayat_bersih[-6:]
    )
    prompt = (
        f"KONTEKS:\n{susun_konteks(context)}\n\n"
        f"RIWAYAT PERCAKAPAN:\n{riwayat_teks or '-'}\n\n"
        f"PERTANYAAN: {query}\n\nJAWABAN:"
    )

    try:
        client = genai.Client(api_key=api_key)
        respons = client.models.generate_content(
            model=ambil_secret("GEMINI_MODEL", DEFAULT_GEMINI_MODEL),
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                max_output_tokens=4096,
            ),
        )
        jawaban = (respons.text or "").strip()
        return jawaban or jawaban_cadangan(context)
    except Exception:
        return jawaban_cadangan(context)


def tampilkan_sumber(sumber):
    if not sumber:
        return
    with st.expander("Sumber dokumen yang digunakan"):
        for i, item in enumerate(sumber, start=1):
            st.markdown(
                f"**{i}. [{item['judul']}]({item['url']})** "
                f"({item['doc_id']} / {item['chunk_id']})"
            )
            st.caption(f"Skor kemiripan: {item['score']:.4f}")
            st.write(item["text"])


if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Chatbot RAG KelpDL")
    st.write("Kelas A - Projek UAS Pembelajaran Mendalam")
    st.write("Korpus dokumen:")
    st.markdown(
        "- Kecerdasan buatan\n"
        "- Pembelajaran mesin\n"
        "- Pembelajaran mendalam\n"
        "- Jaringan saraf tiruan\n"
        "- Model bahasa besar"
    )
    top_k = st.slider("Jumlah dokumen yang diambil (top-k)", 1, 5, 3)
    if ambil_secret("GEMINI_API_KEY"):
        st.success("Gemini API terhubung.")
    else:
        st.warning("GEMINI_API_KEY belum diatur di Secrets.")
    if st.button("Hapus riwayat chat"):
        st.session_state.messages = []
        st.rerun()

st.title("Chatbot RAG")
st.write(
    "Tanyakan sesuatu tentang kecerdasan buatan, pembelajaran mesin, "
    "pembelajaran mendalam, jaringan saraf tiruan, atau model bahasa besar. "
    "Jawaban disusun hanya dari dokumen korpus dan disertai sumbernya."
)

for pesan in st.session_state.messages:
    with st.chat_message(pesan["role"]):
        st.write(pesan["content"])
        if pesan["role"] == "assistant":
            tampilkan_sumber(pesan.get("sources", []))

pertanyaan = st.chat_input("Tulis pertanyaanmu di sini")

if pertanyaan:
    riwayat_sebelumnya = list(st.session_state.messages)
    st.session_state.messages.append(
        {"role": "user", "content": pertanyaan, "sources": []}
    )
    with st.chat_message("user"):
        st.write(pertanyaan)

    with st.chat_message("assistant"):
        if perlu_klarifikasi(pertanyaan, bool(riwayat_sebelumnya)):
            konteks, jawaban, clarify = [], CLARIFY_MESSAGE, True
            st.write(jawaban)
        else:
            with st.spinner("Mencari dokumen dan menyusun jawaban..."):
                konteks = retrieve(
                    query_retrieval(pertanyaan, riwayat_sebelumnya),
                    k=top_k,
                )
                jawaban = generate_answer(
                    pertanyaan, konteks, riwayat_sebelumnya
                )
            clarify = False
            st.write(jawaban)
            tampilkan_sumber(konteks)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": jawaban,
            "sources": konteks,
            "clarify": clarify,
        }
    )
