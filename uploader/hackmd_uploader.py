import os
import requests
import time
import tkinter as tk
from tkinter import filedialog
import sys

print("========================================")
print("   🚀 HackMD 筆記批次上傳與同步工具")
print("   (HackMD Markdown Batch Uploader)")
print("========================================\n")

# [階段 1] 準備工作
print("💡 提示：請先至 HackMD 網頁版「設定 -> API」建立並複製你的 Token")
api_token = input("👉 請貼上你的 HackMD API Token: ").strip()

if not api_token:
    print("❌ Token 不能為空白，程式已結束。")
    input("\n👉 請按 Enter 鍵關閉視窗...")
    sys.exit()

headers = {"Authorization": f"Bearer {api_token}", "Content-Type": "application/json"}

print("\n⏳ 請在跳出的視窗中，選擇你存放 Markdown (.md) 筆記的資料夾...")
root = tk.Tk()
root.withdraw()
root.attributes("-topmost", True)
folder_path = filedialog.askdirectory(title="請選擇要上傳的筆記資料夾")

if not folder_path:
    print("❌ 你取消了選擇資料夾。")
    input("\n👉 請按 Enter 鍵關閉視窗...")
    sys.exit()

all_files = [f for f in os.listdir(folder_path) if f.endswith(".md")]
total_files = len(all_files)

if total_files == 0:
    print("⚠️ 警告：在這個資料夾中沒有找到任何 .md 檔案！")
    input("\n👉 請按 Enter 鍵關閉視窗...")
    sys.exit()

print(f"📊 掃描完畢！共找到 {total_files} 篇筆記準備上傳。")
print("=" * 45)

# [階段 2] 批次上傳作業
attempt_count = 0  # 紀錄嘗試了幾次
success_count = 0  # 紀錄成功了幾次
upload_aborted = False

try:
    for filename in all_files:
        attempt_count += 1
        file_path = os.path.join(folder_path, filename)

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            print(f"❌ 讀取 {filename} 失敗: {e}")
            continue

        data = {
            "title": filename.replace(".md", ""),
            "content": content,
            "readPermission": "owner",
            "writePermission": "owner",
        }

        print(
            f"[{attempt_count}/{total_files}] (按 Ctrl+C 可終止) 🔼 正在上傳: {filename} ... ",
            end="",
            flush=True,
        )

        try:
            response = requests.post(
                "https://api.hackmd.io/v1/notes", headers=headers, json=data
            )
            if response.status_code == 201:
                print("✅ 成功！")
                success_count += 1
            elif response.status_code == 401:
                print("\n❌ 失敗：授權錯誤！請檢查你的 API Token 是否複製完整。")
                upload_aborted = True
                break
            else:
                print(f"❌ 失敗 (狀態碼: {response.status_code}) -> 伺服器回應: {response.text}")
        except Exception as e:
            print(f"❌ 發生網路錯誤: {e}")

        # 系統防護機制：避免短時間大量上傳被伺服器封鎖
        if (
            attempt_count > 0
            and attempt_count % 90 == 0
            and attempt_count < total_files
        ):
            print("\n🛑 [系統防護機制啟動] 為了保護你的帳號不被封鎖，自動暫停 5 分鐘...\n")
            for remaining in range(300, 0, -10):
                print(
                    f"還需等待 {remaining} 秒... (按 Ctrl+C 終止)", end="\r", flush=True
                )
                time.sleep(10)
            print("時間到！重新啟動上傳作業..." + " " * 25 + "\n")
        else:
            time.sleep(1)

except KeyboardInterrupt:
    print("\n\n🛑 [使用者中斷] 已接收到手動終止指令！停止後續上傳。")
    upload_aborted = True

print("-" * 45)
print(f"📊 第一階段結束，本次執行成功上傳了 {success_count} 篇筆記。")

# [階段 3] 自動比對與補傳機制
if not upload_aborted:
    print("\n========================================")
    print("   🔍 啟動雲端比對與漏檔檢查機制")
    print("========================================")

    try:
        res = requests.get("https://api.hackmd.io/v1/notes", headers=headers)
        if res.status_code == 200:
            notes_data = res.json()
            online_titles = set([note.get("title") for note in notes_data])
            local_titles = set([f.replace(".md", "") for f in all_files])
            missing_titles = local_titles - online_titles

            if not missing_titles:
                print("🎉 太棒了！比對結果：100% 成功，所有檔案都已安全抵達雲端！")
            else:
                print(f"⚠️ 檢查發現：有 {len(missing_titles)} 篇筆記在網路傳輸過程中遺漏了：")
                for idx, title in enumerate(missing_titles, 1):
                    print(f"  {idx}. {title}.md")

                choice = (
                    input("\n👉 是否要立即重新上傳這些遺漏的檔案？ (輸入 y 確定，按其他鍵放棄): ")
                    .strip()
                    .lower()
                )
                if choice == "y":
                    print("\n🚀 開始精準重新上傳作業...")
                    for title in missing_titles:
                        filename = f"{title}.md"
                        file_path = os.path.join(folder_path, filename)
                        try:
                            with open(file_path, "r", encoding="utf-8") as f:
                                retry_content = f.read()
                            retry_data = {
                                "title": title,
                                "content": retry_content,
                                "readPermission": "owner",
                                "writePermission": "owner",
                            }
                            print(f"🔼 重新上傳: {filename} ... ", end="", flush=True)
                            resp = requests.post(
                                "https://api.hackmd.io/v1/notes",
                                headers=headers,
                                json=retry_data,
                            )
                            if resp.status_code == 201:
                                print("✅ 成功！")
                            else:
                                print(f"❌ 失敗 (伺服器回應: {resp.text})")
                        except:
                            print("❌ 讀取或連線發生錯誤")
                        time.sleep(1)
                else:
                    print("\n👌 沒問題，保留現狀。你可以隨時再次執行程式。")
        else:
            print(f"❌ 雲端檢查失敗：無法獲取你的 HackMD 資料 (狀態碼 {res.status_code})")
    except Exception as e:
        print(f"❌ 雲端檢查階段發生網路錯誤: {e}")

print("\n========================================")
print("🎉 程式執行完畢，歡迎再次使用！")
input("👉 請按 Enter 鍵關閉視窗...")