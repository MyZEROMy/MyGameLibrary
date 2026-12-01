# 🎮 My Game Library 2.0

**My Game Library** 是一款使用 Python 開發的 Windows 桌面個人遊戲收藏管理系統，提供圖形化介面管理遊戲資料、自訂分類、封面圖片及遊玩進度。

在 **2.0 版本** 中，專案重點從單純的功能實作升級為**工程品質重構**，導入分層架構設計、獨立使用者資料路徑管理、原子寫入防呆機制，以及 `pytest` 自動化測試。

---

## ✨ 功能特色

### 📊 遊戲總覽與統計
- 即時統計全部遊戲數量及各遊玩狀態（尚未遊玩、遊玩中、已完成）分布
- 快速預覽最近新增的遊戲收藏

### 🎮 遊戲資料管理（CRUD）
- 新增、修改、刪除遊戲及查看詳細資訊
- 每筆遊戲皆配置獨立 **UUID 識別碼**，確保在任何篩選與排序狀態下都能精準操作
- 延遲複製封面圖片機制，避免取消新增時產生孤兒圖片檔案

### 🗂️ 遊戲類型管理
- 新增、修改及刪除遊戲類型
- **連動更新與防呆**：修改類型名稱時自動同步更新所有關聯遊戲，並實作存檔失敗回滾（Rollback）機制；禁止刪除仍有遊戲使用的類型

### 🔍 搜尋、篩選與排序
- 支援依遊戲名稱關鍵字模糊搜尋、依遊戲類型篩選及依遊玩狀態檢視
- 支援依遊戲名稱、類型及遊玩狀態排序

### 💾 資料安全與備份便利性
- **程式與資料分離**：使用者資料獨立存放於系統 `AppData\Local\MyGameLibrary`，重新打包或更新版本不會覆蓋原有紀錄
- **原子寫入（Atomic Write）**：透過 `.tmp` 暫存檔寫入後再取代正式檔案，降低寫入中斷導致 JSON 損毀的風險
- 側邊欄內建「開啟資料夾」快捷按鈕，方便隨時檢視或手動備份資料

---

## 🛠️ 使用技術

| 技術 / 工具 | 用途 |
|---|---|
| Python 3.12 | 主要開發語言 |
| Tkinter | 圖形化使用者介面（GUI） |
| Pillow (PIL) | 遊戲封面圖片驗證與縮圖處理 |
| JSON & pathlib | 本地端資料持久化與跨環境路徑管理 |
| pytest | 核心邏輯與資料持久化自動化測試 |
| PyInstaller | 打包為 Windows 獨立執行檔（EXE） |

---

## 📁 專案結構

```text
MyGameLibrary/
│
├── main.py                  # 應用程式進入點與 Tkinter 視窗介面層
├── game_service.py          # 商業邏輯層（遊戲與類型 CRUD、查詢排序、資料驗證與存檔）
├── paths.py                 # 路徑管理模組（集中管理 AppData 資料目錄與測試路徑抽換）
├── test_game_service.py     # pytest 自動化測試套件
│
├── MyGameLibrary.ico        # 應用程式圖示
├── MyGameLibrary.spec       # PyInstaller 打包設定檔
├── requirements.txt         # 專案相依套件清單
├── screenshots/             # 介面展示截圖
└── README.md                # 專案說明文件
```

---

## 🚀 執行與測試方式

### 1. 環境需求
- Python 3.12 或以上版本

### 2. 安裝相依套件
```bash
git clone https://github.com/MyZEROMy/MyGameLibrary.git
cd MyGameLibrary
pip install -r requirements.txt
```

### 3. 啟動應用程式
```bash
python main.py
```
*(首次啟動時，程式會自動於 `AppData\Local\MyGameLibrary` 建立所需的資料夾與 JSON 檔案。)*

### 4. 執行自動化測試
```bash
pytest -v
```

---

## 🖼️ 專案畫面

### 操作流程展示
![My Game Library Demo](screenshots/demo.gif)

### 總覽頁面
![My Game Library Dashboard](screenshots/dashboard.png)

### 全部遊戲頁面
![My Game Library Games](screenshots/games.png)

### 遊戲詳細資訊頁面
![My Game Library Detail](screenshots/game_detail.png)

### 類型管理頁面
![My Game Library Genre Management](screenshots/genre_management.png)

---

## 🏗️ 2.0 架構設計與技術亮點

### 1. 關注點分離（Separation of Concerns）
將原本耦合在單一檔案的邏輯拆分為三層：
- **`paths.py`**：透過依賴注入（Dependency Injection）管理檔案路徑，讓正式環境預設使用 `AppData\Local`，自動化測試時則可無痛切換至臨時目錄。
- **`game_service.py`**：封裝所有資料驗證、搜尋排序與檔案讀寫邏輯，不依賴任何 GUI 元件，確保核心邏輯可獨立測試。
- **`main.py`**：專注於畫面渲染與使用者互動，透過服務層回傳的狀態與訊息顯示對應提示。

### 2. 區分「使用者資料」與「內建資源」路徑
- **使用者資料**（`games.json`、`genres.json`、`covers/`）：統一存放於使用者本機的 `AppData\Local\MyGameLibrary`，解決 `PyInstaller` 重建 `dist` 目錄時資料遺失的問題，並避開桌面同步軟體的檔案鎖定衝突。
- **程式內建資源**（`MyGameLibrary.ico`）：透過 `sys._MEIPASS` 動態解析打包後的唯讀資源路徑，確保視窗圖示在開發與打包環境皆能正常顯示。

### 3. 自動化測試覆蓋（pytest）
利用 `pytest` 內建的 `tmp_path` 隔離測試環境，驗證以下核心情境：
- 遊戲新增、刪除與 UUID 識別管理
- 跨實例重新載入的資料持久化（Persistence）驗證
- 遊戲類型更名時的關聯資料同步更新
- JSON 檔案語法損毀與空白欄位輸入的防呆處理