import requests
import re
import os
import time
import tkinter as tk
from tkinter import filedialog
import sys

print("========================================")
print("   📚 HackMD 書目錄批次下載工具")
print("   (HackMD Book Batch Downloader)")
print("========================================\n")

# 1. 讓使用者輸入網址
raw_url = input("👉 請貼上 HackMD 書本目錄的網址: ").strip()

# 自動防呆：檢查使用者有沒有自己加 /download，沒有的話程式幫他加
if raw_url.endswith("/download"):
    toc_url = raw_url
else:
    toc_url = raw_url + "/download"

base_url = "https://hackmd.io"

# 2. 讓使用者選擇儲存位置
print("\n⏳ 請在跳出的視窗中，選擇你要存檔的資料夾...")

root = tk.Tk()
root.withdraw()
root.attributes("-topmost", True)
save_dir = filedialog.askdirectory(title="請選擇要儲存檔案的資料夾")

# 防呆：如果使用者按了取消或直接關閉視窗
if not save_dir:
    print("❌ 你取消了選擇資料夾，程式已結束。")
    input("\n👉 請按 Enter 鍵關閉視窗...")
    sys.exit()

print(f"📂 準備儲存至: {save_dir}")
print("-" * 40)

# 3. 下載目錄頁的 Markdown 內容
print("正在讀取目錄頁...")
try:
    response = requests.get(toc_url)
    if response.status_code != 200:
        print("❌ 讀取目錄失敗，請確認網址是否正確或具有公開權限。")
        input("\n👉 請按 Enter 鍵關閉視窗...")
        sys.exit()
    toc_text = response.text
except Exception as e:
    print(f"❌ 網路連線發生錯誤: {e}")
    input("\n👉 請按 Enter 鍵關閉視窗...")
    sys.exit()

# 4. 解析目錄，萃取標題與網址
links = re.findall(r"\[(.*?)\]\((.*?)\)", toc_text)

if not links:
    print("⚠️ 在這個網址中沒有找到任何連結，請確認這是一篇 HackMD「書本目錄」筆記。")
    input("\n👉 請按 Enter 鍵關閉視窗...")
    sys.exit()

print(f"總共找到 {len(links)} 篇筆記，準備開始下載！")
print("🚨 【提示】隨時按下鍵盤的 [Ctrl + C] 即可安全終止下載！\n")

# 5. 建立迴圈，逐一下載筆記 (加入中斷與統計機制)
success_count = 0
fail_count = 0
download_aborted = False

try:
    for title, link in links:
        # 補齊相對路徑
        if not link.startswith("http"):
            link = base_url + link

        # 組合出每篇筆記的真實下載網址
        note_download_url = link + "/download"

        # 清理檔名中的非法字元
        safe_title = re.sub(r'[\\/*?:"<>|]', "_", title)

        print(f"📥 正在下載: {safe_title} ... ", end="", flush=True)

        try:
            note_resp = requests.get(note_download_url)
            if note_resp.status_code == 200:
                file_path = os.path.join(save_dir, f"{safe_title}.md")
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(note_resp.text)
                print("✅ 成功！")
                success_count += 1
            else:
                print(f"❌ 失敗 (狀態碼: {note_resp.status_code})")
                fail_count += 1

        except Exception as e:
            print(f"❌ 發生錯誤: {e}")
            fail_count += 1

        # 下載暫停，避免免費帳號額度上限被觸發
        time.sleep(1)

except KeyboardInterrupt:
    print("\n\n🛑 [使用者中斷] 已接收到手動終止指令！停止後續下載作業。")
    download_aborted = True

# 6. 狀態總結與結束停留畫面
print("\n" + "=" * 40)
if download_aborted:
    print("⚠️ 執行已提前終止。")
else:
    print("🎉 全部筆記處理完畢！")

print(f"📊 執行報告：共嘗試 {success_count + fail_count} 篇，成功 {success_count} 篇，失敗 {fail_count} 篇。")
print("========================================")

# 結束停留防閃退
input("\n👉 請按 Enter 鍵關閉視窗...")