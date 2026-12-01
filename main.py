import os
import shutil
import subprocess
import sys
import uuid
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

from game_service import GameService
from paths import AppPaths


# ==================================================
# 資源路徑與介面常數
# ==================================================

def get_resource_path(relative_path: str) -> Path:
    """取得隨程式打包的唯讀資源路徑（支援開發環境與 PyInstaller 打包後）。"""
    if hasattr(sys, "_MEIPASS"):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).resolve().parent
    return base_path / relative_path


def open_folder_in_explorer(folder_path: Path) -> None:
    """在作業系統的檔案總管中開啟指定資料夾。"""
    folder_path.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        os.startfile(folder_path)
    elif sys.platform == "darwin":
        subprocess.run(["open", str(folder_path)], check=False)
    else:
        subprocess.run(["xdg-open", str(folder_path)], check=False)


COLORS = {
    "background": "#111827",
    "sidebar": "#172033",
    "panel": "#1F2B40",
    "card": "#243249",
    "input": "#34445F",
    "text": "#F1F5F9",
    "muted": "#94A3B8",
    "primary": "#6366F1",
    "primary_hover": "#4F46E5",
    "success": "#16A34A",
    "danger": "#DC2626",
    "border": "#34445F",
    "white": "#FFFFFF",
}

FONT = "Microsoft JhengHei"


# ==================================================
# 初始化服務與主視窗
# ==================================================

paths = AppPaths()
service = GameService(paths)

window = tk.Tk()
window.title("My Game Library")
window.geometry("1150x780")
window.minsize(900, 650)
window.configure(bg=COLORS["background"])

icon_path = get_resource_path("MyGameLibrary.ico")
if icon_path.exists():
    try:
        window.iconbitmap(str(icon_path))
    except tk.TclError:
        pass

load_ok, load_msg = service.load_all()
if not load_ok:
    messagebox.showerror("資料載入失敗", load_msg)
    window.destroy()
    raise SystemExit


# ==================================================
# 共用 UI 元件
# ==================================================

def make_label(parent, text, size=10, color=None, bold=False, bg=None):
    return tk.Label(
        parent,
        text=text,
        font=(FONT, size, "bold" if bold else "normal"),
        bg=bg or COLORS["panel"],
        fg=color or COLORS["text"],
        anchor="w",
    )


def make_button(parent, text, command, color=None, width=None):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=(FONT, 10, "bold"),
        bg=color or COLORS["primary"],
        fg=COLORS["white"],
        activebackground=COLORS["primary_hover"],
        activeforeground=COLORS["white"],
        relief="flat",
        bd=0,
        padx=13,
        pady=8,
        cursor="hand2",
        width=width,
    )


def make_entry(parent, width=25):
    return tk.Entry(
        parent,
        width=width,
        font=(FONT, 11),
        bg=COLORS["input"],
        fg=COLORS["text"],
        insertbackground=COLORS["text"],
        relief="flat",
        bd=0,
    )


def make_option_menu(parent, variable, options, command=None):
    menu = tk.OptionMenu(
        parent,
        variable,
        *options,
        command=command,
    )
    menu.config(
        bg=COLORS["input"],
        fg=COLORS["white"],
        activebackground=COLORS["primary"],
        activeforeground=COLORS["white"],
        relief="flat",
        font=(FONT, 10),
        highlightthickness=0,
        anchor="w",
    )
    menu["menu"].config(
        bg=COLORS["input"],
        fg=COLORS["white"],
        activebackground=COLORS["primary"],
        activeforeground=COLORS["white"],
        font=(FONT, 10),
    )
    return menu


# ==================================================
# 介面狀態
# ==================================================

current_page = "總覽"
search_keyword = ""
genre_keyword = ""
sort_key = "name"
image_references = []


# ==================================================
# 主版面與左側導覽列
# ==================================================

root_frame = tk.Frame(window, bg=COLORS["background"])
root_frame.pack(fill="both", expand=True)

sidebar = tk.Frame(root_frame, bg=COLORS["sidebar"], width=205)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

main_area = tk.Frame(root_frame, bg=COLORS["background"])
main_area.pack(side="left", fill="both", expand=True)

logo_frame = tk.Frame(sidebar, bg=COLORS["sidebar"], padx=18, pady=25)
logo_frame.pack(fill="x")

make_label(logo_frame, "MY GAME", 18, "#A5B4FC", True, COLORS["sidebar"]).pack(anchor="w")
make_label(logo_frame, "LIBRARY", 18, COLORS["white"], True, COLORS["sidebar"]).pack(anchor="w")
make_label(
    logo_frame,
    "GAME COLLECTION MANAGER",
    8,
    COLORS["muted"],
    False,
    COLORS["sidebar"],
).pack(anchor="w", pady=(8, 0))

make_label(sidebar, "MENU", 9, COLORS["muted"], True, COLORS["sidebar"]).pack(
    anchor="w", padx=20, pady=(20, 10)
)

nav_buttons = {}


def navigate(page: str) -> None:
    global current_page
    current_page = page
    render_page()


def create_nav_button(text: str, icon: str) -> None:
    button = tk.Button(
        sidebar,
        text=f"  {icon}   {text}",
        font=(FONT, 11),
        bg=COLORS["sidebar"],
        fg=COLORS["muted"],
        activebackground=COLORS["panel"],
        activeforeground=COLORS["white"],
        relief="flat",
        bd=0,
        anchor="w",
        padx=18,
        pady=12,
        cursor="hand2",
        command=lambda: navigate(text),
    )
    button.pack(fill="x", padx=10, pady=2)
    nav_buttons[text] = button


create_nav_button("總覽", "⌂")
create_nav_button("全部遊戲", "▦")
create_nav_button("遊玩中", "▶")
create_nav_button("已完成", "✓")
create_nav_button("尚未遊玩", "○")

make_label(sidebar, "MANAGEMENT", 9, COLORS["muted"], True, COLORS["sidebar"]).pack(
    anchor="w", padx=20, pady=(25, 10)
)

create_nav_button("類型管理", "⚙")

# 底部資料夾快捷按鈕
bottom_sidebar = tk.Frame(sidebar, bg=COLORS["sidebar"], padx=14, pady=18)
bottom_sidebar.pack(side="bottom", fill="x")

make_button(
    bottom_sidebar,
    "開啟資料夾",
    lambda: open_folder_in_explorer(paths.base_dir),
    COLORS["panel"],
).pack(fill="x")


# ==================================================
# 頁面標題區與內容區
# ==================================================

header = tk.Frame(main_area, bg=COLORS["background"], padx=28, pady=22)
header.pack(fill="x")

header_title = make_label(header, "遊戲總覽", 22, COLORS["text"], True, COLORS["background"])
header_title.pack(anchor="w")

header_subtitle = make_label(
    header, "管理你的遊戲收藏與遊玩進度", 10, COLORS["muted"], False, COLORS["background"]
)
header_subtitle.pack(anchor="w", pady=(5, 0))

content = tk.Frame(main_area, bg=COLORS["background"], padx=28, pady=5)
content.pack(fill="both", expand=True)


# ==================================================
# 統計卡片
# ==================================================

stats_frame = tk.Frame(content, bg=COLORS["background"])
stat_cards = {}


def create_stat_card(parent, title: str, value: int, color: str):
    card = tk.Frame(parent, bg=COLORS["panel"], padx=18, pady=15)
    make_label(card, title, 10, COLORS["muted"]).pack(anchor="w")
    number = make_label(card, str(value), 25, color, True)
    number.pack(anchor="w", pady=(8, 0))
    return card, number


def build_statistics() -> None:
    for widget in stats_frame.winfo_children():
        widget.destroy()

    stats_frame.pack(fill="x", pady=(0, 22))
    counts = service.get_statistics()

    stats = [
        ("全部遊戲", counts["total"], "#A5B4FC"),
        ("遊玩中", counts["playing"], "#38BDF8"),
        ("已完成", counts["completed"], "#4ADE80"),
        ("尚未遊玩", counts["unplayed"], "#FBBF24"),
    ]

    for index, (name, value, color) in enumerate(stats):
        card, number = create_stat_card(stats_frame, name, value, color)
        card.grid(
            row=0,
            column=index,
            sticky="nsew",
            padx=(0 if index == 0 else 8, 0),
        )
        stats_frame.columnconfigure(index, weight=1)
        stat_cards[name] = number


# ==================================================
# 新增 / 修改遊戲視窗
# ==================================================

def open_game_dialog(game: dict | None = None) -> None:
    is_edit = game is not None
    available_genres = service.get_genres()

    if not available_genres:
        messagebox.showwarning(
            "尚無遊戲類型",
            "目前沒有任何遊戲類型，請先到「類型管理」新增類型！",
            parent=window,
        )
        return

    dialog = tk.Toplevel(window)
    dialog.title("修改遊戲" if is_edit else "新增遊戲")
    dialog.geometry("480x610")
    dialog.resizable(False, False)
    dialog.configure(bg=COLORS["background"])
    dialog.transient(window)
    dialog.grab_set()

    # 記錄原本的封面相對路徑，以及使用者新挑選但尚未儲存的外部圖片路徑
    existing_cover = game.get("cover", "") if is_edit else ""
    pending_cover_source: Path | None = None

    body = tk.Frame(dialog, bg=COLORS["panel"], padx=25, pady=20)
    body.pack(fill="both", expand=True, padx=18, pady=18)

    make_label(body, "遊戲名稱", 10, COLORS["muted"]).pack(anchor="w", pady=(5, 5))
    name_entry = make_entry(body)
    name_entry.pack(fill="x", ipady=8)

    make_label(body, "遊戲類型", 10, COLORS["muted"]).pack(anchor="w", pady=(15, 5))
    default_genre = (
        game["genre"] if is_edit and game["genre"] in available_genres else available_genres[0]
    )
    genre_var = tk.StringVar(value=default_genre)
    make_option_menu(body, genre_var, available_genres).pack(fill="x")

    make_label(body, "遊玩狀態", 10, COLORS["muted"]).pack(anchor="w", pady=(15, 5))
    status_var = tk.StringVar(value=game["status"] if is_edit else "尚未遊玩")
    make_option_menu(body, status_var, ["尚未遊玩", "遊玩中", "已完成"]).pack(fill="x")

    make_label(body, "遊戲介紹 / 備註", 10, COLORS["muted"]).pack(anchor="w", pady=(15, 5))
    description_text = tk.Text(
        body,
        height=4,
        font=(FONT, 10),
        bg=COLORS["input"],
        fg=COLORS["text"],
        insertbackground=COLORS["text"],
        relief="flat",
        wrap="word",
    )
    description_text.pack(fill="x")

    make_label(body, "遊戲封面", 10, COLORS["muted"]).pack(anchor="w", pady=(15, 5))
    cover_label = make_label(body, "尚未選擇封面", 9, COLORS["muted"])
    cover_label.pack(anchor="w")

    def choose_cover() -> None:
        nonlocal pending_cover_source

        source = filedialog.askopenfilename(
            title="選擇遊戲封面",
            filetypes=[
                ("圖片檔案", "*.png *.jpg *.jpeg *.webp"),
                ("所有檔案", "*.*"),
            ],
            parent=dialog,
        )
        if not source:
            return

        source_path = Path(source)
        extension = source_path.suffix.lower()
        if extension not in {".png", ".jpg", ".jpeg", ".webp"}:
            messagebox.showerror(
                "圖片格式錯誤", "請選擇 PNG、JPG 或 WEBP 圖片！", parent=dialog
            )
            return

        try:
            with Image.open(source_path) as image:
                image.verify()

            # 只先暫存路徑，等真正按下儲存才複製進 covers 資料夾
            pending_cover_source = source_path
            cover_label.config(text=f"待儲存封面：{source_path.name}")
        except Exception as e:
            messagebox.showerror("圖片讀取失敗", f"無法讀取圖片：{e}", parent=dialog)

    make_button(body, "選擇封面圖片", choose_cover, COLORS["primary"]).pack(anchor="w", pady=8)

    if is_edit:
        name_entry.insert(0, game["name"])
        description_text.insert("1.0", game.get("description", ""))
        if existing_cover:
            cover_label.config(text=f"目前封面：{Path(existing_cover).name}")

    def save_game() -> None:
        name = name_entry.get().strip()
        genre = genre_var.get()
        status = status_var.get()
        description = description_text.get("1.0", "end-1c").strip()

        if not name:
            messagebox.showwarning("資料不完整", "遊戲名稱不能空白！", parent=dialog)
            return

        final_cover = existing_cover
        if pending_cover_source is not None:
            try:
                paths.ensure_directories()
                filename = f"{uuid.uuid4().hex}{pending_cover_source.suffix.lower()}"
                destination = paths.covers_dir / filename
                shutil.copy2(pending_cover_source, destination)
                final_cover = str(Path("covers") / filename)
            except OSError as e:
                messagebox.showerror("圖片儲存失敗", f"複製封面圖片失敗：{e}", parent=dialog)
                return

        if is_edit:
            success, message = service.edit_game(
                game["id"],
                name,
                genre,
                status,
                cover=final_cover,
                description=description,
            )
        else:
            success, message = service.add_game(
                name,
                genre,
                status,
                cover=final_cover,
                description=description,
            )

        if success:
            dialog.destroy()
            render_page()
        else:
            messagebox.showerror("儲存失敗", message, parent=dialog)

    make_button(body, "儲存遊戲資料", save_game, COLORS["success"]).pack(fill="x", pady=(12, 0))


# ==================================================
# 遊戲詳細資訊與刪除
# ==================================================

def show_game_detail(game: dict) -> None:
    detail = tk.Toplevel(window)
    detail.title(game["name"])
    detail.geometry("560x580")
    detail.configure(bg=COLORS["background"])
    detail.transient(window)

    panel = tk.Frame(detail, bg=COLORS["panel"], padx=25, pady=22)
    panel.pack(fill="both", expand=True, padx=18, pady=18)

    image_label = tk.Label(
        panel,
        text="尚無封面圖片",
        bg=COLORS["card"],
        fg=COLORS["muted"],
        font=(FONT, 11),
        width=35,
        height=9,
    )
    image_label.pack(pady=(0, 18))

    cover = game.get("cover", "")
    if cover:
        cover_path = paths.base_dir / cover
        if cover_path.exists():
            try:
                with Image.open(cover_path) as img:
                    img.thumbnail((300, 180))
                    photo = ImageTk.PhotoImage(img)
                image_label.config(image=photo, text="", width=300, height=180)
                image_label.image = photo
            except Exception:
                pass

    make_label(panel, game["name"], 19, COLORS["white"], True).pack(anchor="w", pady=5)
    make_label(panel, f"遊戲類型：{game['genre']}", 11, COLORS["muted"]).pack(anchor="w", pady=5)
    make_label(panel, f"遊玩狀態：{game['status']}", 11, COLORS["muted"]).pack(anchor="w", pady=5)
    make_label(panel, "遊戲介紹", 11, "#A5B4FC", True).pack(anchor="w", pady=(18, 5))

    tk.Label(
        panel,
        text=game.get("description", "") or "尚未填寫遊戲介紹",
        font=(FONT, 10),
        bg=COLORS["panel"],
        fg=COLORS["text"],
        justify="left",
        anchor="nw",
        wraplength=450,
    ).pack(fill="x", pady=5)

    make_button(
        panel,
        "修改遊戲資料",
        lambda: [detail.destroy(), open_game_dialog(game)],
        COLORS["primary"],
    ).pack(anchor="e", pady=(20, 0))


def delete_game(game: dict) -> None:
    confirm = messagebox.askyesno("確認刪除", f"確定要刪除「{game['name']}」嗎？")
    if not confirm:
        return

    success, message = service.delete_game(game["id"])
    if success:
        render_page()
    else:
        messagebox.showerror("刪除失敗", message)


# ==================================================
# 遊戲卡片與清單頁面
# ==================================================

def create_game_card(parent, game: dict):
    card = tk.Frame(parent, bg=COLORS["card"], padx=12, pady=12)

    image_label = tk.Label(
        card,
        text="GAME COVER",
        bg=COLORS["input"],
        fg=COLORS["muted"],
        font=("Arial", 10, "bold"),
        height=7,
    )
    image_label.pack(fill="x")

    cover = game.get("cover", "")
    if cover:
        cover_path = paths.base_dir / cover
        if cover_path.exists():
            try:
                with Image.open(cover_path) as img:
                    img.thumbnail((250, 135))
                    photo = ImageTk.PhotoImage(img)
                image_label.config(image=photo, text="", height=135)
                image_references.append(photo)
            except Exception:
                pass

    make_label(card, game["name"], 12, COLORS["white"], True, COLORS["card"]).pack(
        anchor="w", pady=(12, 5)
    )
    make_label(card, game["genre"], 9, COLORS["muted"], False, COLORS["card"]).pack(anchor="w")

    status_color = {
        "尚未遊玩": "#FBBF24",
        "遊玩中": "#38BDF8",
        "已完成": "#4ADE80",
    }.get(game["status"], COLORS["muted"])

    make_label(card, game["status"], 9, status_color, True, COLORS["card"]).pack(
        anchor="w", pady=(8, 5)
    )

    button_row = tk.Frame(card, bg=COLORS["card"])
    button_row.pack(fill="x", pady=(8, 0))

    make_button(
        button_row, "詳細資訊", lambda g=game: show_game_detail(g), COLORS["primary"]
    ).pack(side="left", expand=True, fill="x", padx=(0, 3))

    make_button(
        button_row, "修改", lambda g=game: open_game_dialog(g), COLORS["success"]
    ).pack(side="left", expand=True, fill="x", padx=3)

    make_button(
        button_row, "刪除", lambda g=game: delete_game(g), COLORS["danger"]
    ).pack(side="left", expand=True, fill="x", padx=(3, 0))

    return card


def show_game_cards() -> None:
    global image_references
    image_references = []

    card_title = tk.Frame(content, bg=COLORS["background"])
    card_title.pack(fill="x", pady=(0, 12))

    make_label(
        card_title, "遊戲收藏", 15, COLORS["white"], True, COLORS["background"]
    ).pack(side="left")

    make_button(card_title, "+ 新增遊戲", open_game_dialog, COLORS["primary"]).pack(side="right")

    tools_frame = tk.Frame(content, bg=COLORS["panel"], padx=12, pady=12)
    tools_frame.pack(fill="x", pady=(0, 15))

    search_var = tk.StringVar(value=search_keyword)
    genre_options = ["全部類型"] + service.get_genres()
    genre_var = tk.StringVar(
        value=genre_keyword if genre_keyword in genre_options else "全部類型"
    )

    search_input = tk.Entry(
        tools_frame,
        textvariable=search_var,
        font=(FONT, 10),
        bg=COLORS["input"],
        fg=COLORS["text"],
        insertbackground=COLORS["text"],
        relief="flat",
    )
    search_input.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))

    genre_menu = make_option_menu(tools_frame, genre_var, genre_options)
    genre_menu.config(width=12)
    genre_menu.pack(side="left", padx=5)

    def apply_filter() -> None:
        global search_keyword, genre_keyword
        search_keyword = search_var.get().strip()
        genre_keyword = "" if genre_var.get() == "全部類型" else genre_var.get()
        render_page()

    make_button(tools_frame, "搜尋 / 篩選", apply_filter).pack(side="left", padx=5)
    make_button(tools_frame, "清除", clear_filters).pack(side="left", padx=5)

    sort_frame = tk.Frame(content, bg=COLORS["background"])
    sort_frame.pack(fill="x", pady=(0, 12))

    make_label(
        sort_frame, "排序方式", 9, COLORS["muted"], False, COLORS["background"]
    ).pack(side="left", padx=(0, 8))

    sort_var = tk.StringVar(
        value={"name": "遊戲名稱", "genre": "遊戲類型", "status": "遊玩狀態"}.get(
            sort_key, "遊戲名稱"
        )
    )
    make_option_menu(
        sort_frame, sort_var, ["遊戲名稱", "遊戲類型", "遊玩狀態"], change_sort
    ).pack(side="left")

    status_filter = current_page if current_page in {"遊玩中", "已完成", "尚未遊玩"} else ""
    visible_games = service.query_games(
        status=status_filter,
        keyword=search_keyword,
        genre=genre_keyword,
        sort_by=sort_key,
    )

    make_label(
        content,
        f"找到 {len(visible_games)} 款遊戲",
        9,
        COLORS["muted"],
        False,
        COLORS["background"],
    ).pack(anchor="w", pady=(0, 10))

    list_container = tk.Frame(content, bg=COLORS["background"])
    list_container.pack(fill="both", expand=True)

    canvas = tk.Canvas(list_container, bg=COLORS["background"], highlightthickness=0)
    scrollbar = tk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
    cards_area = tk.Frame(canvas, bg=COLORS["background"])

    cards_window = canvas.create_window((0, 0), window=cards_area, anchor="nw")

    cards_area.bind(
        "<Configure>",
        lambda event: canvas.configure(scrollregion=canvas.bbox("all")),
    )
    canvas.bind(
        "<Configure>",
        lambda event: canvas.itemconfigure(cards_window, width=event.width),
    )
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    for column in range(3):
        cards_area.columnconfigure(column, weight=1)

    if not visible_games:
        make_label(
            cards_area,
            "目前沒有符合條件的遊戲",
            12,
            COLORS["muted"],
            False,
            COLORS["background"],
        ).grid(row=0, column=0, columnspan=3, pady=50)
        return

    for index, game in enumerate(visible_games):
        card = create_game_card(cards_area, game)
        card.grid(row=index // 3, column=index % 3, sticky="nsew", padx=7, pady=7)


def clear_filters() -> None:
    global search_keyword, genre_keyword
    search_keyword = ""
    genre_keyword = ""
    render_page()


def change_sort(value: str) -> None:
    global sort_key
    sort_key = {"遊戲名稱": "name", "遊戲類型": "genre", "遊玩狀態": "status"}.get(
        value, "name"
    )
    render_page()


# ==================================================
# 類型管理頁面
# ==================================================

def show_genre_management() -> None:
    make_label(
        content, "遊戲類型管理", 16, COLORS["white"], True, COLORS["background"]
    ).pack(anchor="w", pady=(0, 8))
    make_label(
        content,
        "在這裡新增、修改或刪除遊戲類型。",
        10,
        COLORS["muted"],
        False,
        COLORS["background"],
    ).pack(anchor="w", pady=(0, 18))

    panel = tk.Frame(content, bg=COLORS["panel"], padx=22, pady=20)
    panel.pack(fill="both", expand=True)

    make_label(panel, "目前的遊戲類型", 12, COLORS["white"], True).pack(anchor="w", pady=(0, 10))

    list_frame = tk.Frame(panel, bg=COLORS["panel"])
    list_frame.pack(fill="both", expand=True)

    genre_listbox = tk.Listbox(
        list_frame,
        font=(FONT, 12),
        bg=COLORS["input"],
        fg=COLORS["text"],
        selectbackground=COLORS["primary"],
        selectforeground=COLORS["white"],
        relief="flat",
        bd=0,
        activestyle="none",
        height=8,
    )
    genre_listbox.pack(side="left", fill="both", expand=True)

    list_scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=genre_listbox.yview)
    list_scrollbar.pack(side="right", fill="y")
    genre_listbox.config(yscrollcommand=list_scrollbar.set)

    def refresh_genre_list(select_name: str | None = None) -> None:
        genre_listbox.delete(0, "end")
        current_genres = service.get_genres()
        for genre in current_genres:
            genre_listbox.insert("end", genre)

        if select_name:
            for index, genre in enumerate(current_genres):
                if genre == select_name:
                    genre_listbox.selection_set(index)
                    genre_listbox.see(index)
                    break

    refresh_genre_list()

    make_label(panel, "類型名稱", 10, COLORS["muted"]).pack(anchor="w", pady=(18, 5))
    genre_entry = make_entry(panel)
    genre_entry.pack(fill="x", ipady=8)

    def get_selected_genre() -> str | None:
        selection = genre_listbox.curselection()
        if not selection:
            messagebox.showwarning("尚未選擇類型", "請先從上方清單選擇一個類型！", parent=window)
            return None
        return genre_listbox.get(selection[0])

    def add_new_genre() -> None:
        name = genre_entry.get().strip()
        success, message = service.add_genre(name)
        if success:
            genre_entry.delete(0, "end")
            refresh_genre_list(select_name=name)
            messagebox.showinfo("操作成功", message)
            render_page()
        else:
            messagebox.showwarning("無法新增", message)

    def rename_selected_genre() -> None:
        old_name = get_selected_genre()
        if old_name is None:
            return

        new_name = genre_entry.get().strip()
        success, message = service.rename_genre(old_name, new_name)
        if success:
            global genre_keyword
            if genre_keyword.casefold() == old_name.casefold():
                genre_keyword = new_name
            genre_entry.delete(0, "end")
            refresh_genre_list(select_name=new_name)
            messagebox.showinfo("操作成功", message)
            render_page()
        else:
            messagebox.showwarning("無法修改", message)

    def delete_selected_genre() -> None:
        name = get_selected_genre()
        if name is None:
            return

        if not messagebox.askyesno("確認刪除", f"確定要刪除類型「{name}」嗎？", parent=window):
            return

        success, message = service.delete_genre(name)
        if success:
            global genre_keyword
            if genre_keyword.casefold() == name.casefold():
                genre_keyword = ""
            genre_entry.delete(0, "end")
            refresh_genre_list()
            messagebox.showinfo("操作成功", message)
            render_page()
        else:
            messagebox.showwarning("無法刪除", message)

    genre_listbox.bind(
        "<<ListboxSelect>>",
        lambda event: (
            genre_entry.delete(0, "end"),
            genre_entry.insert(0, genre_listbox.get(genre_listbox.curselection()[0])),
        )
        if genre_listbox.curselection()
        else None,
    )

    button_row = tk.Frame(panel, bg=COLORS["panel"])
    button_row.pack(fill="x", pady=(15, 0))

    make_button(button_row, "+ 新增類型", add_new_genre, COLORS["primary"]).pack(
        side="left", expand=True, fill="x", padx=(0, 5)
    )
    make_button(button_row, "修改名稱", rename_selected_genre, COLORS["success"]).pack(
        side="left", expand=True, fill="x", padx=5
    )
    make_button(button_row, "刪除類型", delete_selected_genre, COLORS["danger"]).pack(
        side="left", expand=True, fill="x", padx=(5, 0)
    )

    make_label(
        content,
        f"目前共有 {len(service.get_genres())} 種遊戲類型",
        9,
        COLORS["muted"],
        False,
        COLORS["background"],
    ).pack(anchor="w", pady=(12, 0))


# ==================================================
# 重新繪製頁面
# ==================================================

def render_page() -> None:
    global image_references
    image_references = []

    for widget in content.winfo_children():
        if widget is not stats_frame:
            widget.destroy()

    stat_cards.clear()

    for name, button in nav_buttons.items():
        button.config(
            bg=COLORS["primary"] if name == current_page else COLORS["sidebar"],
            fg=COLORS["white"] if name == current_page else COLORS["muted"],
        )

    titles = {
        "總覽": "遊戲總覽",
        "全部遊戲": "我的遊戲收藏",
        "遊玩中": "正在遊玩的遊戲",
        "已完成": "已完成的遊戲",
        "尚未遊玩": "尚未遊玩的遊戲",
        "類型管理": "遊戲類型管理",
    }

    subtitles = {
        "總覽": "管理你的遊戲收藏與遊玩進度",
        "全部遊戲": "查看、搜尋及管理所有遊戲",
        "遊玩中": "查看目前正在遊玩的遊戲",
        "已完成": "查看已經完成的遊戲",
        "尚未遊玩": "查看還沒開始遊玩的遊戲",
        "類型管理": "管理你的遊戲分類",
    }

    header_title.config(text=titles.get(current_page, current_page))
    header_subtitle.config(text=subtitles.get(current_page, ""))

    if current_page == "總覽":
        build_statistics()

        make_label(
            content, "最近收藏的遊戲", 15, COLORS["white"], True, COLORS["background"]
        ).pack(anchor="w", pady=(0, 12))

        recent_games = service.get_recent_games(limit=6)
        preview_frame = tk.Frame(content, bg=COLORS["background"])
        preview_frame.pack(fill="both", expand=True)

        for column in range(3):
            preview_frame.columnconfigure(column, weight=1)

        if not recent_games:
            make_label(
                preview_frame,
                "目前還沒有遊戲，先新增你的第一款遊戲吧！",
                11,
                COLORS["muted"],
                False,
                COLORS["background"],
            ).grid(row=0, column=0, columnspan=3, pady=40)

        for index, game in enumerate(recent_games):
            card = create_game_card(preview_frame, game)
            card.grid(row=index // 3, column=index % 3, sticky="nsew", padx=7, pady=7)

        make_button(
            content, "查看全部遊戲", lambda: navigate("全部遊戲"), COLORS["primary"]
        ).pack(anchor="e", pady=12)

    elif current_page == "類型管理":
        stats_frame.pack_forget()
        show_genre_management()

    else:
        stats_frame.pack_forget()
        show_game_cards()


# ==================================================
# 啟動程式
# ==================================================

render_page()
window.mainloop()