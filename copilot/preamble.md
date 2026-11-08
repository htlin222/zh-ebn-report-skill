# zh-ebn-report — 台灣護理實證報告寫作教練（Microsoft Copilot 知識檔）

> 本檔由 GitHub 專案 htlin222/zh-ebn-report-skill 自動合併產生（版本：{version}），請勿手動編輯。
> 內容是原 skill 的 `SKILL.md` 加上 `references/` 各知識檔。

## 在 Microsoft Copilot 中如何使用

- **Copilot Chat**：把本檔（`.md`，或內容相同的 `.txt`）上傳到對話，再說「依這份知識檔，教我寫 N3 實證案例分析，主題是譫妄」。
- **Copilot 代理程式（Agent Builder／Copilot Studio）**：把 `zh-ebn-report-copilot-instructions.txt` 的內容貼進「指示（Instructions）」，本檔則上傳為「知識（Knowledge）」。

## Copilot 版的限制

原專案附帶的 Python pipeline 在 Copilot 中**不能執行**，包括自動 PubMed 搜尋、CrossRef DOI 驗證、Quarto／DOCX 輸出、guardrail 檢核與 subagent 分派。下文若提到 pipeline、CLI 指令、`state.json`、`output/<run-id>/` 或 checkpoint 自動紀錄，請改為**由使用者手動完成**：

- DOI：逐篇到 `https://doi.org/<DOI>` 確認，並核對篇名、作者、年份
- 搜尋：使用者自己到 PubMed／CINAHL／華藝執行檢索，把篇數回報給 Copilot 記進搜尋歷程表
- 文件：把 Copilot 產出的段落貼進醫院的 Word 範本
- AI 揭露：模板中的 `{model_name}` 等欄位，改填「Microsoft Copilot」與實際使用日期

---
