# 📚 HackMD Sync Toolkit｜HackMD 筆記批次下載與上傳工具

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)

一套用 Python 打造的 HackMD 知識庫搬遷工具組，解決 HackMD 原生介面**不支援資料夾批次下載／上傳**的痛點。包含兩支可獨立執行的小工具：

| 工具 | 功能 | 程式 |
|------|------|------|
| 📥 **Downloader** | 輸入「書本目錄」網址，批次爬取並下載整套筆記為 `.md` 檔 | [`downloader/hackmd_downloader.py`](downloader/hackmd_downloader.py) |
| 🔼 **Uploader** | 選擇本地資料夾，透過 HackMD API 批次上傳所有 `.md`，並自動比對補傳 | [`uploader/hackmd_uploader.py`](uploader/hackmd_uploader.py) |

兩者搭配即可完成「**雲端下載 → 本地編輯 → 重新上傳同步**」的完整工作流。

---

## ✨ 核心功能 (Features)

### 📥 Downloader — 批次下載
* **🔗 智慧解析**：用正規表達式 (Regex) 精準萃取目錄頁中所有文章標題與真實下載連結。
* **📁 視覺化選單**：整合 `tkinter` 呼叫作業系統內建的資料夾選擇視窗。
* **🛡️ 防呆機制**：自動補齊 `/download` API 路徑、過濾檔名非法字元、加入禮貌性延遲避免造成伺服器負擔。
* **🛑 可中斷 (Graceful Exit)**：支援 `Ctrl + C` 隨時安全終止，結束後輸出成功／失敗統計報告。

<!-- 下載器執行畫面：補一張下載器的截圖後，將檔案放到 docs/downloader_demo.png 並取消下一行註解 -->
<!-- ![下載器執行畫面](docs/downloader_demo.png) -->

### 🔼 Uploader — 批次上傳與同步
* **📁 一鍵批次上傳**：自動掃描資料夾內所有 `.md` 檔並上傳至你的個人 HackMD 帳號。
* **🛡️ 智慧防禦 (Rate Limiting)**：每上傳滿 90 篇自動暫停 5 分鐘，避免瞬間大量請求被伺服器封鎖。
* **🔍 雲端雙重驗證**：上傳結束後自動將「本地檔案」與「HackMD 雲端」交叉比對，抓出因網路波動遺漏的檔案。
* **🔄 互動式精準補傳**：針對遺漏檔案提供一鍵重新上傳，無需全部重來。

> 上傳器執行畫面（含上傳進度、防禦機制與雲端比對）：

![上傳器執行畫面](docs/uploader_demo.png)

---

## 🛠️ 使用技術 (Tech Stack)
* **Python 3.x**
* [`requests`](https://pypi.org/project/requests/)：處理 HTTP 請求與 HackMD REST API 串接。
* `re`：解析 Markdown 超連結結構。
* `tkinter` & `os`：GUI 資料夾選擇視窗與本機檔案系統操作。

---

## 🚀 快速開始 (Quick Start)

### 1. 安裝依賴套件
```bash
pip install -r requirements.txt
```

### 2. 執行下載工具
```bash
python downloader/hackmd_downloader.py
```
依提示貼上 HackMD「書本目錄」網址，並選擇儲存資料夾即可。

### 3. 執行上傳工具
```bash
python uploader/hackmd_uploader.py
```
依提示貼上你的 HackMD API Token，並選擇要上傳的 `.md` 資料夾即可。

---

## 🔑 如何取得 HackMD API Token？（上傳工具需要）
> 上傳工具需透過 API Token 存取你的帳號，下載工具則不需要。

1. **登入 HackMD**，點擊右上角個人頭像 →「設定 (Settings)」。
2. 在左側選單點擊 **「API」**。
3. 點擊 **「發行 Token (Generate Token)」**，輸入任意名稱後確認。
4. 畫面出現的長字串即為你的 Token，**請立刻複製**（僅顯示一次）。

執行上傳工具時，將這串 Token 貼入程式視窗即可。

---

## 🔒 安全性說明 (Security)
* **Token 不落地**：API Token 僅在程式執行時由你手動輸入，**不會被寫入任何檔案、不會被硬編碼於原始碼中**，程式結束即從記憶體釋放。
* **最小權限**：上傳的筆記預設權限為 `owner`（僅本人可讀寫）。
* 本工具僅與官方端點 `https://api.hackmd.io` 及 `https://hackmd.io` 通訊，不會將你的資料傳送至任何第三方。

> ⚠️ 請妥善保管你的 API Token，不要將它貼到任何公開場合或提交進版本控制。

---

## 📁 專案結構 (Project Structure)
```
.
├── downloader/
│   └── hackmd_downloader.py   # 批次下載工具
├── uploader/
│   └── hackmd_uploader.py     # 批次上傳與同步工具
├── docs/
│   └── uploader_demo.png      # 上傳器執行畫面（下載器截圖可日後補上）
├── requirements.txt
├── LICENSE
└── README.md
```

---

## 📄 授權 (License)
本專案採用 [MIT License](LICENSE) 授權。
