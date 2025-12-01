# Stat-only AI vs Human Analyzer

本專案是一個基於**統計語言學指標**的 AI / Human 文本分析工具，  
不使用任何 LLM API、不需模型、可離線運作，適合展示、研究與教學用途。

---

## 功能特色

- 支援檔案上傳（PDF / Word / TXT）  
- 可直接貼文字分析  
- 免費版 Streamlit 可部署  
- 不需模型、不吃記憶體  
- 即時顯示分析結果  
- 多指標融合 AI 機率估計  

---

## 使用的分析指標

本系統使用下列統計語言學特徵進行分析：

### Burstiness（語言節奏變異度）
衡量句長波動程度。  
AI 通常節奏較穩定，人類寫作變化較大。

---

### Lexical Diversity (TTR)
詞彙多樣性指標。  
重複用詞多 → 偏 AI；詞彙豐富 → 偏 Human。

---

### Zipf’s Law 偏差
檢查詞頻分布是否符合自然語言分布。  
偏離越大 → 語言結構越異常。

---

### Repetition Score（n-gram 重複率）
分析連續詞組的重複程度，  
AI 文通常出現較多固定搭配或模式化語句。

---

## AI 機率如何計算？

各指標加權融合（權重可自行調整）：

```math
AI\ Score =
0.35 \times (1 - Burstiness)
+ 0.25 \times (1 - TTR)
+ 0.20 \times Zipf\ Deviation
+ 0.20 \times Repetition\ Rate
```

所有指標會先正規化後再融合，輸出最終 AI 百分比。

## 快速部署（Streamlit 免費版）

### 1. 下載/Clone 專案

```bash
git clone https://github.com/yourname/ai-detector-lite.git
cd ai-detector-lite
```

### 2. 安裝套件

```bash
pip install -r requirements.txt
```

### 3. 本地執行

```bash
streamlit run app.py
```

### 4. 線上部署（免費）

1. 推送至 GitHub
2. 前往 https://streamlit.io
3. 建立新 App 並指定 app.py
4. Deploy 即可

## 使用須知

此工具為**統計分析工具**，不保證結果完全準確：

- 短文本（< 100 字）準確度下降
- 技術文件、學術摘要易誤判
- ESL / 非母語寫作者可能偏 AI
- AI 可透過 prompt 設計降低被偵測率

---

## 適合用途

- 教學示範  
- 原型測試  
- AI 寫作風格分析  
- 研究用輔助工具  
- Demo / 展示  

---



## 授權

本專案使用 MIT License，可自由修改與散佈，請保留原作者資訊。

---