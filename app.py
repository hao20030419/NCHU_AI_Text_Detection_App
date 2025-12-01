import streamlit as st
import re
import numpy as np
from collections import Counter
import io

# 讀 PDF / Word 用
import PyPDF2
import docx

st.set_page_config(page_title="Stat-only AI Detector", layout="centered")
st.title("📊 Stat-only AI vs Human Analyzer")
st.caption("純統計分析｜支援 PDF / Word / TXT 上傳｜不用 API")

# -------------------------
# 檔案上傳 Port
# -------------------------
uploaded_file = st.file_uploader(
    "📁 上傳文件（支援 .txt / .pdf / .docx）",
    type=["txt", "pdf", "docx"]
)

text_input = st.text_area("✍️ 或直接貼上文字", height=220)

# -------------------------
# 讀檔工具
# -------------------------
def read_txt(file):
    return file.read().decode("utf-8", errors="ignore")

def read_pdf(file):
    reader = PyPDF2.PdfReader(file)
    pages = []
    for page in reader.pages:
        content = page.extract_text()
        if content:
            pages.append(content)
    return "\n".join(pages)

def read_docx(file):
    doc = docx.Document(io.BytesIO(file.read()))
    return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

# -------------------------
# 取得文字
# -------------------------
def extract_text(file, text_input):
    if file is None:
        return text_input

    if file.name.endswith(".txt"):
        return read_txt(file)
    elif file.name.endswith(".pdf"):
        return read_pdf(file)
    elif file.name.endswith(".docx"):
        return read_docx(file)
    else:
        return ""

text = extract_text(uploaded_file, text_input)

# -------------------------
# 基本工具
# -------------------------
def clean_words(text):
    return re.findall(r"\b\w+\b", text.lower())

def split_sentences(text):
    return [s.strip() for s in re.split(r'[.!?。！？\n]', text) if s.strip()]

# -------------------------
# 指標
# -------------------------
def burstiness_score(text):
    sentences = split_sentences(text)
    if len(sentences) < 3:
        return 0.0
    lengths = [len(s) for s in sentences]
    return round(np.std(lengths) / np.mean(lengths), 3) if np.mean(lengths) else 0.0

def lexical_diversity(text):
    words = clean_words(text)
    return round(len(set(words)) / len(words), 3) if words else 0.0

def zipf_deviation(text):
    words = clean_words(text)
    if len(words) < 20:
        return 0.0

    freq = Counter(words)
    sorted_freq = sorted(freq.values(), reverse=True)
    ranks = np.arange(1, len(sorted_freq) + 1)
    freqs = np.array(sorted_freq)

    slope, _ = np.polyfit(np.log(ranks), np.log(freqs), 1)
    return round(abs(slope + 1), 3)

def repetition_score(text, n=3):
    words = clean_words(text)
    if len(words) < n + 5:
        return 0.0

    ngrams = list(zip(*[words[i:] for i in range(n)]))
    return round(1 - len(set(ngrams)) / len(ngrams), 3) if ngrams else 0.0

# -------------------------
# 正規化
# -------------------------
def normalize(val, vmin, vmax):
    return min(max((val - vmin) / (vmax - vmin), 0), 1) if vmax > vmin else 0

# -------------------------
# 融合分數
# -------------------------
def fused_ai_score(burst, ttr, zipf, rep):
    b = normalize(burst, 0.0, 0.8)
    t = normalize(ttr, 0.1, 0.7)
    z = normalize(zipf, 0.0, 0.6)
    r = normalize(rep, 0.0, 0.6)

    score = (
        0.35 * (1 - b) +
        0.25 * (1 - t) +
        0.20 * z +
        0.20 * r
    )
    return round(score * 100, 1), b, t, z, r

# -------------------------
# UI
# -------------------------
if st.button("開始分析"):
    if not text or not text.strip():
        st.warning("請上傳檔案或貼上文字")
    else:
        with st.spinner("分析中..."):
            burst = burstiness_score(text)
            ttr = lexical_diversity(text)
            zipf = zipf_deviation(text)
            rep = repetition_score(text)

            final, b, t, z, r = fused_ai_score(burst, ttr, zipf, rep)

        st.success("分析完成 ✅")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("AI 統計分數", f"{final}%")
            st.metric("Burstiness", burst)
            st.metric("詞彙多樣性 (TTR)", ttr)

        with col2:
            st.metric("Zipf 偏差", zipf)
            st.metric("重複度", rep)

        st.markdown("### 🔎 指標解讀")

        def explain(name, val):
            return (
                f"{name}：偏 AI"
                if val < 0.3 else
                f"{name}：偏 Human"
                if val > 0.6 else
                f"{name}：中間區間"
            )

        st.write(explain("語言節奏（Burstiness）", b))
        st.write(explain("詞彙多樣性（TTR）", t))
        st.write(explain("Zipf 分布自然度", 1 - z))
        st.write(explain("重複行為", 1 - r))

        st.markdown("### ✅ 總結")
        if final > 70:
            st.error("統計特徵高度偏向 AI 生成")
        elif final < 40:
            st.success("統計特徵偏向人類撰寫")
        else:
            st.warning("結果介於 AI 與 Human 之間，信心中等")

        st.markdown("### ⚠ 注意")
        st.info("本工具僅為統計分析，對短文或專業文件（論文、技術文件）準確度較低，請搭配人工判斷。")