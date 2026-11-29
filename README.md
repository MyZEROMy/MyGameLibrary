### 使用 Python 執行

1. 安裝 Python 3.12 或更新版本。
2. 安裝 Pillow：

   pip install Pillow

3. 執行 gui_test.py。

首次啟動時，程式會自動建立 games.json 和 genres.json，
不需要手動準備資料檔案。
# 🎮 My Game Library

**My Game Library** 是一款使用 Python 開發的個人遊戲收藏管理系統，透過圖形化介面管理遊戲資料、分類、封面圖片及遊玩進度。

本專案從基礎 Python 程式開始，逐步開發成具有完整管理功能的 Windows 桌面應用程式。

---

## ✨ 功能特色

### 📊 遊戲總覽
- 顯示遊戲數量統計
- 分類統計遊玩狀態
- 管理個人遊戲收藏

### 🎮 遊戲管理
- 新增遊戲
- 修改遊戲資料
- 刪除遊戲
- 查看遊戲詳細資訊

### 🗂️ 遊戲分類
- 新增遊戲類型
- 修改類型名稱
- 刪除未使用的類型
- 防止刪除仍有遊戲使用的類型

### 🔍 搜尋與篩選
- 依遊戲名稱搜尋
- 依遊戲類型篩選
- 依名稱、類型及遊玩狀態排序

### 🖼️ 封面管理
- 新增遊戲封面
- 顯示遊戲封面圖片
- 管理封面圖片檔案

### 💾 資料保存
- 使用 JSON 儲存遊戲資料
- 使用 JSON 獨立管理遊戲類型
- 重新啟動後保留資料

---

## 🛠️ 使用技術

| 技術 | 用途 |
|---|---|
| Python 3.12 | 主要開發語言 |
| Tkinter | 圖形化使用者介面 |
| JSON | 資料儲存 |
| Pillow | 圖片處理 |
| pathlib | 檔案路徑管理 |
| PyInstaller | Windows EXE 打包 |

---

## 📁 專案結構

```text
MyGameLibrary/
│
├── gui_test.py
├── game_functions.py
├── main.py
│
├── games.json
├── genres.json
│
├── covers/
│
├── MyGameLibrary.ico
├── MyGameLibrary.spec
│
├── README.md
│
├── backup/
└── release_test/
```

---

## 🚀 執行方式

### 方法一：執行 Python 程式

先安裝 Pillow：

```bash
pip install Pillow
```

接著執行：

```bash
python gui_test.py
```

### 方法二：執行 Windows EXE

進入 `release_test/MyGameLibrary/` 資料夾，執行：

```text
MyGameLibrary.exe
```

請確保 `games.json`、`genres.json` 和 `covers` 資料夾與 EXE 位於相同的程式資料夾中。

---
## 專案畫面

### 總覽頁面

![My Game Library Dashboard](screenshots/dashboard.png)

### 全部遊戲頁面

![My Game Library Games](screenshots/games.png)

### 遊戲詳細資訊頁面

![My Game Library Detail](screenshots/game_detail.png)

### 類型管理頁面

![My Game Library Genre Management](screenshots/genre_management.png)

## 📌 開發成果

本專案完成了從基礎 Python 程式、圖形化介面設計、資料管理，到 Windows EXE 打包的完整開發流程。

透過這個專案，實際練習了：

- Python 函式與模組化設計
- Tkinter GUI 開發
- JSON 檔案讀寫
- CRUD 資料管理
- 圖片處理與檔案管理
- 程式除錯與功能測試
- PyInstaller 應用程式打包

---

## 👨‍💻 Project

**Project Name:** My Game Library  
**Language:** Python  
**Platform:** Windows Desktop Application  
**Status:** Core Features Completed

## 開發技術與實作重點

### 1. 模組化程式設計
將圖形介面與遊戲資料處理功能分開，讓程式結構更容易維護與擴充。

### 2. JSON 資料管理
使用 JSON 儲存遊戲與類型資料，讓使用者重新開啟程式後仍能保留資料。

### 3. 檔案路徑管理
使用 Python `pathlib` 處理檔案路徑，並針對一般 Python 執行環境與 PyInstaller 打包環境進行不同的路徑設定。

### 4. 圖形介面設計
使用 Tkinter 建立桌面管理介面，包含側邊導覽列、統計資訊、遊戲清單與詳細資訊視窗。

### 5. 程式打包
使用 PyInstaller 將 Python 程式打包成 Windows 可執行檔（EXE），並進行實際執行測試。

## 開發挑戰與解決方式

### 1. 執行環境的檔案路徑問題

**遇到的問題：**

Python 程式直接執行與 PyInstaller 打包成 EXE 後，程式所在位置的判斷方式不同，可能造成資料檔案無法正常讀取。

**解決方式：**

使用 `sys.frozen` 判斷目前的執行環境，搭配 `pathlib` 設定正確的資料路徑。

### 2. 遊戲資料保存問題

**遇到的問題：**

打包程式時，如果沒有妥善處理資料檔案的位置，可能造成原有遊戲資料無法正常讀取。

**解決方式：**

將遊戲資料與程式分開保存，使用外部 JSON 檔案管理資料，並測試打包後的執行結果。

### 3. GitHub 公開資料管理

**遇到的問題：**

公開程式碼時，需要避免將個人遊戲清單與封面圖片等資料一併公開。

**解決方式：**

使用 `.gitignore` 排除個人資料、封面圖片、備份資料與打包產物，只公開必要的程式碼與作品展示圖片。
