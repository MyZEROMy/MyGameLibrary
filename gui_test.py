
import tkinter as tk
from tkinter import messagebox, filedialog
from pathlib import Path
from PIL import Image, ImageTk
import shutil
import uuid
import game_functions


# ==================================================
# 路徑與顏色
# ==================================================

BASE_DIR = game_functions.BASE_DIR
COVER_DIR = game_functions.COVER_DIR
COVER_DIR.mkdir(parents=True, exist_ok=True)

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
    "white": "#FFFFFF"
}

FONT = "Microsoft JhengHei"


# ==================================================
# 建立主視窗
# ==================================================

window = tk.Tk()
window.title("My Game Library")
window.geometry("1150x780")
window.minsize(900, 650)
window.configure(bg=COLORS["background"])

if game_functions.games is None:
    messagebox.showerror("資料載入失敗", "請檢查 games.json！")
    window.destroy()
    raise SystemExit

if game_functions.genres is None:
    messagebox.showerror("資料載入失敗", "請檢查 genres.json！")
    window.destroy()
    raise SystemExit


# ==================================================
# 共用元件
# ==================================================

def make_label(parent, text, size=10, color=None, bold=False, bg=None):
    return tk.Label(
        parent,
        text=text,
        font=(FONT, size, "bold" if bold else "normal"),
        bg=bg or COLORS["panel"],
        fg=color or COLORS["text"],
        anchor="w"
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
        width=width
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
        bd=0
    )


def make_option_menu(parent, variable, options, command=None):
    menu = tk.OptionMenu(
        parent,
        variable,
        *options,
        command=command
    )
    menu.config(
        bg=COLORS["input"],
        fg=COLORS["white"],
        activebackground=COLORS["primary"],
        activeforeground=COLORS["white"],
        relief="flat",
        font=(FONT, 10),
        highlightthickness=0,
        anchor="w"
    )
    menu["menu"].config(
        bg=COLORS["input"],
        fg=COLORS["white"],
        activebackground=COLORS["primary"],
        activeforeground=COLORS["white"],
        font=(FONT, 10)
    )
    return menu


# ==================================================
# 全域狀態
# ==================================================

current_page = "總覽"
search_keyword = ""
genre_keyword = ""
sort_key = "name"
image_references = []


# ==================================================
# 主版面
# ==================================================

root_frame = tk.Frame(window, bg=COLORS["background"])
root_frame.pack(fill="both", expand=True)

sidebar = tk.Frame(
    root_frame,
    bg=COLORS["sidebar"],
    width=205
)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

main_area = tk.Frame(
    root_frame,
    bg=COLORS["background"]
)
main_area.pack(side="left", fill="both", expand=True)


# ==================================================
# 左側導覽列
# ==================================================

logo_frame = tk.Frame(
    sidebar,
    bg=COLORS["sidebar"],
    padx=18,
    pady=25
)
logo_frame.pack(fill="x")

make_label(
    logo_frame, "MY GAME", 18, "#A5B4FC", True, COLORS["sidebar"]
).pack(anchor="w")

make_label(
    logo_frame, "LIBRARY", 18, COLORS["white"], True, COLORS["sidebar"]
).pack(anchor="w")

make_label(
    logo_frame,
    "GAME COLLECTION MANAGER",
    8,
    COLORS["muted"],
    False,
    COLORS["sidebar"]
).pack(anchor="w", pady=(8, 0))

make_label(
    sidebar, "MENU", 9, COLORS["muted"], True, COLORS["sidebar"]
).pack(anchor="w", padx=20, pady=(25, 10))

nav_buttons = {}


def navigate(page):
    global current_page
    current_page = page
    render_page()


def create_nav_button(text, icon):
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
        command=lambda: navigate(text)
    )
    button.pack(fill="x", padx=10, pady=2)
    nav_buttons[text] = button


create_nav_button("總覽", "⌂")
create_nav_button("全部遊戲", "▦")
create_nav_button("遊玩中", "▶")
create_nav_button("已完成", "✓")
create_nav_button("尚未遊玩", "○")

make_label(
    sidebar,
    "MANAGEMENT",
    9,
    COLORS["muted"],
    True,
    COLORS["sidebar"]
).pack(anchor="w", padx=20, pady=(30, 10))

create_nav_button("類型管理", "⚙")

make_label(
    sidebar,
    "管理你的遊戲收藏",
    9,
    COLORS["muted"],
    False,
    COLORS["sidebar"]
).pack(anchor="w", padx=20, pady=(20, 0))


# ==================================================
# 頁面標題區
# ==================================================

header = tk.Frame(
    main_area,
    bg=COLORS["background"],
    padx=28,
    pady=22
)
header.pack(fill="x")

header_title = make_label(
    header,
    "遊戲總覽",
    22,
    COLORS["text"],
    True,
    COLORS["background"]
)
header_title.pack(anchor="w")

header_subtitle = make_label(
    header,
    "管理你的遊戲收藏與遊玩進度",
    10,
    COLORS["muted"],
    False,
    COLORS["background"]
)
header_subtitle.pack(anchor="w", pady=(5, 0))


# ==================================================
# 主要內容區
# ==================================================

content = tk.Frame(
    main_area,
    bg=COLORS["background"],
    padx=28,
    pady=5
)
content.pack(fill="both", expand=True)


# ==================================================
# 統計卡片
# ==================================================

stats_frame = tk.Frame(
    content,
    bg=COLORS["background"]
)

stat_cards = {}


def create_stat_card(parent, title, value, color):
    card = tk.Frame(
        parent,
        bg=COLORS["panel"],
        padx=18,
        pady=15
    )

    make_label(card, title, 10, COLORS["muted"]).pack(anchor="w")

    number = make_label(card, str(value), 25, color, True)
    number.pack(anchor="w", pady=(8, 0))

    return card, number


def update_statistics():
    total = len(game_functions.games)

    counts = {
        "全部遊戲": total,
        "遊玩中": sum(g["status"] == "遊玩中" for g in game_functions.games),
        "已完成": sum(g["status"] == "已完成" for g in game_functions.games),
        "尚未遊玩": sum(g["status"] == "尚未遊玩" for g in game_functions.games)
    }

    for name, value in counts.items():
        if name in stat_cards:
            stat_cards[name].config(text=str(value))


def build_statistics():
    for widget in stats_frame.winfo_children():
        widget.destroy()

    stats_frame.pack(fill="x", pady=(0, 22))

    stats = [
        ("全部遊戲", "#A5B4FC"),
        ("遊玩中", "#38BDF8"),
        ("已完成", "#4ADE80"),
        ("尚未遊玩", "#FBBF24")
    ]

    for index, (name, color) in enumerate(stats):
        value = (
            len(game_functions.games)
            if name == "全部遊戲"
            else sum(
                g["status"] == name
                for g in game_functions.games
            )
        )

        card, number = create_stat_card(
            stats_frame, name, value, color
        )

        card.grid(
            row=0,
            column=index,
            sticky="nsew",
            padx=(0 if index == 0 else 8, 0)
        )

        stats_frame.columnconfigure(index, weight=1)
        stat_cards[name] = number


# ==================================================
# 遊戲資料視窗
# ==================================================

def open_game_dialog(game=None):

    is_edit = game is not None

    available_genres = game_functions.get_genres()

    if not available_genres:
        messagebox.showwarning(
            "尚無遊戲類型",
            "目前沒有任何遊戲類型，請先到「類型管理」新增類型！",
            parent=window
        )
        return

    dialog = tk.Toplevel(window)
    dialog.title("修改遊戲" if is_edit else "新增遊戲")
    dialog.geometry("480x610")
    dialog.resizable(False, False)
    dialog.configure(bg=COLORS["background"])
    dialog.transient(window)
    dialog.grab_set()

    selected_cover = game.get("cover", "") if is_edit else ""

    body = tk.Frame(
        dialog,
        bg=COLORS["panel"],
        padx=25,
        pady=20
    )
    body.pack(fill="both", expand=True, padx=18, pady=18)

    make_label(body, "遊戲名稱", 10, COLORS["muted"]).pack(
        anchor="w", pady=(5, 5)
    )

    name_entry = make_entry(body)
    name_entry.pack(fill="x", ipady=8)

    make_label(body, "遊戲類型", 10, COLORS["muted"]).pack(
        anchor="w", pady=(15, 5)
    )

    default_genre = (
        game["genre"] if is_edit and game["genre"] in available_genres
        else available_genres[0]
    )

    genre_var = tk.StringVar(value=default_genre)

    genre_menu = make_option_menu(
        body,
        genre_var,
        available_genres
    )
    genre_menu.pack(fill="x")

    make_label(body, "遊玩狀態", 10, COLORS["muted"]).pack(
        anchor="w", pady=(15, 5)
    )

    status_var = tk.StringVar(
        value=game["status"] if is_edit else "尚未遊玩"
    )

    status_menu = make_option_menu(
        body,
        status_var,
        ["尚未遊玩", "遊玩中", "已完成"]
    )
    status_menu.pack(fill="x")

    make_label(
        body, "遊戲介紹 / 備註", 10, COLORS["muted"]
    ).pack(anchor="w", pady=(15, 5))

    description_text = tk.Text(
        body,
        height=4,
        font=(FONT, 10),
        bg=COLORS["input"],
        fg=COLORS["text"],
        insertbackground=COLORS["text"],
        relief="flat",
        wrap="word"
    )
    description_text.pack(fill="x")

    make_label(body, "遊戲封面", 10, COLORS["muted"]).pack(
        anchor="w", pady=(15, 5)
    )

    cover_label = make_label(
        body, "尚未選擇封面", 9, COLORS["muted"]
    )
    cover_label.pack(anchor="w")

    def choose_cover():
        nonlocal selected_cover

        source = filedialog.askopenfilename(
            title="選擇遊戲封面",
            filetypes=[
                ("圖片檔案", "*.png *.jpg *.jpeg *.webp"),
                ("所有檔案", "*.*")
            ]
        )

        if not source:
            return

        try:
            extension = Path(source).suffix.lower()

            if extension not in [".png", ".jpg", ".jpeg", ".webp"]:
                messagebox.showerror(
                    "圖片格式錯誤",
                    "請選擇 PNG、JPG 或 WEBP 圖片！",
                    parent=dialog
                )
                return

            with Image.open(source) as image:
                image.verify()

            filename = f"{uuid.uuid4().hex}{extension}"
            destination = COVER_DIR / filename

            shutil.copy2(source, destination)

            selected_cover = str(Path("covers") / filename)

            cover_label.config(
                text=f"已選擇：{Path(source).name}"
            )

        except Exception as e:
            messagebox.showerror(
                "圖片讀取失敗",
                str(e),
                parent=dialog
            )

    make_button(
        body, "選擇封面圖片", choose_cover, COLORS["primary"]
    ).pack(anchor="w", pady=8)

    if is_edit:
        name_entry.insert(0, game["name"])
        description_text.insert("1.0", game.get("description", ""))

        if selected_cover:
            cover_label.config(
                text=f"目前封面：{Path(selected_cover).name}"
            )

    def save_game():
        name = name_entry.get().strip()
        genre = genre_var.get()
        status = status_var.get()
        description = description_text.get("1.0", "end-1c").strip()

        if not name:
            messagebox.showwarning(
                "資料不完整",
                "遊戲名稱不能空白！",
                parent=dialog
            )
            return

        if genre not in game_functions.get_genres():
            messagebox.showwarning(
                "類型不存在",
                "這個遊戲類型已不存在，請重新選擇！",
                parent=dialog
            )
            return

        try:
            if is_edit:
                index = next(
                    (
                        i + 1
                        for i, item in enumerate(game_functions.games)
                        if item is game
                    ),
                    None
                )

                if index is None:
                    messagebox.showerror(
                        "修改失敗",
                        "找不到原本的遊戲資料！",
                        parent=dialog
                    )
                    return

                success = game_functions.edit_game(
                    index,
                    name,
                    genre,
                    status,
                    game_functions.games,
                    cover=selected_cover,
                    description=description
                )

            else:
                success = game_functions.add_game(
                    name,
                    genre,
                    status,
                    game_functions.games,
                    cover=selected_cover,
                    description=description
                )

            if success:
                dialog.destroy()
                render_page()
            else:
                messagebox.showerror(
                    "儲存失敗",
                    "遊戲資料無法儲存！",
                    parent=dialog
                )

        except Exception as e:
            messagebox.showerror(
                "操作失敗", str(e), parent=dialog
            )

    make_button(
        body, "儲存遊戲資料", save_game, COLORS["success"]
    ).pack(fill="x", pady=(12, 0))


# ==================================================
# 遊戲詳細資訊
# ==================================================

def show_game_detail(game):

    detail = tk.Toplevel(window)
    detail.title(game["name"])
    detail.geometry("560x580")
    detail.configure(bg=COLORS["background"])
    detail.transient(window)

    panel = tk.Frame(
        detail,
        bg=COLORS["panel"],
        padx=25,
        pady=22
    )
    panel.pack(fill="both", expand=True, padx=18, pady=18)

    image_label = tk.Label(
        panel,
        text="尚無封面圖片",
        bg=COLORS["card"],
        fg=COLORS["muted"],
        font=(FONT, 11),
        width=35,
        height=9
    )
    image_label.pack(pady=(0, 18))

    cover = game.get("cover", "")

    if cover:
        cover_path = BASE_DIR / cover

        if cover_path.exists():
            try:
                image = Image.open(cover_path)
                image.thumbnail((300, 180))
                photo = ImageTk.PhotoImage(image)

                image_label.config(
                    image=photo,
                    text="",
                    width=300,
                    height=180
                )
                image_label.image = photo

            except Exception:
                pass

    make_label(
        panel, game["name"], 19, COLORS["white"], True
    ).pack(anchor="w", pady=5)

    make_label(
        panel, f"遊戲類型：{game['genre']}", 11, COLORS["muted"]
    ).pack(anchor="w", pady=5)

    make_label(
        panel, f"遊玩狀態：{game['status']}", 11, COLORS["muted"]
    ).pack(anchor="w", pady=5)

    make_label(
        panel, "遊戲介紹", 11, "#A5B4FC", True
    ).pack(anchor="w", pady=(18, 5))

    description = tk.Label(
        panel,
        text=game.get("description", "") or "尚未填寫遊戲介紹",
        font=(FONT, 10),
        bg=COLORS["panel"],
        fg=COLORS["text"],
        justify="left",
        anchor="nw",
        wraplength=450
    )
    description.pack(fill="x", pady=5)

    make_button(
        panel,
        "修改遊戲資料",
        lambda: [detail.destroy(), open_game_dialog(game)],
        COLORS["primary"]
    ).pack(anchor="e", pady=(20, 0))


# ==================================================
# 刪除遊戲
# ==================================================

def delete_game(game):

    confirm = messagebox.askyesno(
        "確認刪除",
        f"確定要刪除「{game['name']}」嗎？"
    )

    if not confirm:
        return

    index = next(
        (
            i + 1
            for i, item in enumerate(game_functions.games)
            if item is game
        ),
        None
    )

    if index is None:
        messagebox.showerror("刪除失敗", "找不到這款遊戲！")
        return

    try:
        success = game_functions.delete_game(
            index, game_functions.games
        )

        if success:
            render_page()
        else:
            messagebox.showerror(
                "刪除失敗", "遊戲資料儲存失敗！"
            )

    except Exception as e:
        messagebox.showerror("刪除失敗", str(e))


# ==================================================
# 遊戲卡片
# ==================================================

def create_game_card(parent, game):

    card = tk.Frame(
        parent,
        bg=COLORS["card"],
        padx=12,
        pady=12
    )

    image_label = tk.Label(
        card,
        text="GAME COVER",
        bg=COLORS["input"],
        fg=COLORS["muted"],
        font=("Arial", 10, "bold"),
        height=7
    )
    image_label.pack(fill="x")

    cover = game.get("cover", "")

    if cover:
        cover_path = BASE_DIR / cover

        if cover_path.exists():
            try:
                image = Image.open(cover_path)
                image.thumbnail((250, 135))
                photo = ImageTk.PhotoImage(image)

                image_label.config(
                    image=photo,
                    text="",
                    height=135
                )
                image_references.append(photo)

            except Exception:
                pass

    make_label(
        card, game["name"], 12, COLORS["white"], True, COLORS["card"]
    ).pack(anchor="w", pady=(12, 5))

    make_label(
        card, game["genre"], 9, COLORS["muted"], False, COLORS["card"]
    ).pack(anchor="w")

    status_color = {
        "尚未遊玩": "#FBBF24",
        "遊玩中": "#38BDF8",
        "已完成": "#4ADE80"
    }.get(game["status"], COLORS["muted"])

    make_label(
        card,
        game["status"],
        9,
        status_color,
        True,
        COLORS["card"]
    ).pack(anchor="w", pady=(8, 5))

    button_row = tk.Frame(card, bg=COLORS["card"])
    button_row.pack(fill="x", pady=(8, 0))

    make_button(
        button_row,
        "詳細資訊",
        lambda g=game: show_game_detail(g),
        COLORS["primary"]
    ).pack(side="left", expand=True, fill="x", padx=(0, 3))

    make_button(
        button_row,
        "修改",
        lambda g=game: open_game_dialog(g),
        COLORS["success"]
    ).pack(side="left", expand=True, fill="x", padx=3)

    make_button(
        button_row,
        "刪除",
        lambda g=game: delete_game(g),
        COLORS["danger"]
    ).pack(side="left", expand=True, fill="x", padx=(3, 0))

    return card


# ==================================================
# 遊戲清單與篩選
# ==================================================

def get_visible_games():

    result = list(game_functions.games)

    if current_page in ["遊玩中", "已完成", "尚未遊玩"]:
        result = [
            game for game in result
            if game["status"] == current_page
        ]

    if search_keyword:
        result = [
            game for game in result
            if search_keyword.lower() in game["name"].lower()
        ]

    if genre_keyword:
        result = [
            game for game in result
            if game["genre"].casefold() == genre_keyword.casefold()
        ]

    result = sorted(
        result,
        key=lambda game: game.get(sort_key, game["name"]).casefold()
    )

    return result


def show_game_cards():

    global image_references
    image_references = []

    card_title = tk.Frame(content, bg=COLORS["background"])
    card_title.pack(fill="x", pady=(0, 12))

    make_label(
        card_title,
        "遊戲收藏",
        15,
        COLORS["white"],
        True,
        COLORS["background"]
    ).pack(side="left")

    make_button(
        card_title,
        "+ 新增遊戲",
        open_game_dialog,
        COLORS["primary"]
    ).pack(side="right")

    tools_frame = tk.Frame(
        content,
        bg=COLORS["panel"],
        padx=12,
        pady=12
    )
    tools_frame.pack(fill="x", pady=(0, 15))

    search_var = tk.StringVar(value=search_keyword)
    genre_options = ["全部類型"] + game_functions.get_genres()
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
        relief="flat"
    )
    search_input.pack(
        side="left",
        fill="x",
        expand=True,
        ipady=8,
        padx=(0, 8)
    )

    genre_menu = make_option_menu(
        tools_frame,
        genre_var,
        genre_options
    )
    genre_menu.config(width=12)
    genre_menu.pack(side="left", padx=5)

    def apply_filter():
        global search_keyword, genre_keyword

        search_keyword = search_var.get().strip()
        genre_keyword = (
            "" if genre_var.get() == "全部類型"
            else genre_var.get()
        )

        render_page()

    make_button(
        tools_frame, "搜尋 / 篩選", apply_filter
    ).pack(side="left", padx=5)

    make_button(
        tools_frame, "清除", clear_filters
    ).pack(side="left", padx=5)

    sort_frame = tk.Frame(
        content, bg=COLORS["background"]
    )
    sort_frame.pack(fill="x", pady=(0, 12))

    make_label(
        sort_frame,
        "排序方式",
        9,
        COLORS["muted"],
        False,
        COLORS["background"]
    ).pack(side="left", padx=(0, 8))

    sort_var = tk.StringVar(
        value={
            "name": "遊戲名稱",
            "genre": "遊戲類型",
            "status": "遊玩狀態"
        }.get(sort_key, "遊戲名稱")
    )

    sort_menu = make_option_menu(
        sort_frame,
        sort_var,
        ["遊戲名稱", "遊戲類型", "遊玩狀態"],
        change_sort
    )
    sort_menu.pack(side="left")

    games = get_visible_games()

    make_label(
        content,
        f"找到 {len(games)} 款遊戲",
        9,
        COLORS["muted"],
        False,
        COLORS["background"]
    ).pack(anchor="w", pady=(0, 10))

    list_container = tk.Frame(
        content, bg=COLORS["background"]
    )
    list_container.pack(fill="both", expand=True)

    canvas = tk.Canvas(
        list_container,
        bg=COLORS["background"],
        highlightthickness=0
    )
    scrollbar = tk.Scrollbar(
        list_container,
        orient="vertical",
        command=canvas.yview
    )

    cards_area = tk.Frame(
        canvas, bg=COLORS["background"]
    )

    cards_window = canvas.create_window(
        (0, 0),
        window=cards_area,
        anchor="nw"
    )

    cards_area.bind(
        "<Configure>",
        lambda event: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )

    canvas.bind(
        "<Configure>",
        lambda event: canvas.itemconfigure(
            cards_window,
            width=event.width
        )
    )

    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    for column in range(3):
        cards_area.columnconfigure(column, weight=1)

    if not games:
        make_label(
            cards_area,
            "目前沒有符合條件的遊戲",
            12,
            COLORS["muted"],
            False,
            COLORS["background"]
        ).grid(
            row=0,
            column=0,
            columnspan=3,
            pady=50
        )
        return

    for index, game in enumerate(games):
        card = create_game_card(cards_area, game)
        card.grid(
            row=index // 3,
            column=index % 3,
            sticky="nsew",
            padx=7,
            pady=7
        )


def clear_filters():
    global search_keyword, genre_keyword

    search_keyword = ""
    genre_keyword = ""
    render_page()


def change_sort(value):
    global sort_key

    sort_key = {
        "遊戲名稱": "name",
        "遊戲類型": "genre",
        "遊玩狀態": "status"
    }.get(value, "name")

    render_page()


# ==================================================
# 類型管理頁面
# ==================================================

def show_genre_management():

    make_label(
        content,
        "遊戲類型管理",
        16,
        COLORS["white"],
        True,
        COLORS["background"]
    ).pack(anchor="w", pady=(0, 8))

    make_label(
        content,
        "在這裡新增、修改或刪除遊戲類型。",
        10,
        COLORS["muted"],
        False,
        COLORS["background"]
    ).pack(anchor="w", pady=(0, 18))

    panel = tk.Frame(
        content,
        bg=COLORS["panel"],
        padx=22,
        pady=20
    )
    panel.pack(fill="both", expand=True)

    make_label(
        panel,
        "目前的遊戲類型",
        12,
        COLORS["white"],
        True
    ).pack(anchor="w", pady=(0, 10))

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
        height=8
    )
    genre_listbox.pack(
        side="left", fill="both", expand=True
    )

    list_scrollbar = tk.Scrollbar(
        list_frame,
        orient="vertical",
        command=genre_listbox.yview
    )
    list_scrollbar.pack(side="right", fill="y")
    genre_listbox.config(yscrollcommand=list_scrollbar.set)

    def refresh_genre_list(select_name=None):
        genre_listbox.delete(0, "end")

        for genre in game_functions.get_genres():
            genre_listbox.insert("end", genre)

        if select_name:
            for index, genre in enumerate(game_functions.get_genres()):
                if genre == select_name:
                    genre_listbox.selection_set(index)
                    genre_listbox.see(index)
                    break

    refresh_genre_list()

    make_label(
        panel,
        "類型名稱",
        10,
        COLORS["muted"]
    ).pack(anchor="w", pady=(18, 5))

    genre_entry = make_entry(panel)
    genre_entry.pack(fill="x", ipady=8)

    def get_selected_genre():
        selection = genre_listbox.curselection()

        if not selection:
            messagebox.showwarning(
                "尚未選擇類型",
                "請先從上方清單選擇一個類型！",
                parent=window
            )
            return None

        return genre_listbox.get(selection[0])

    def add_new_genre():
        name = genre_entry.get().strip()

        success, message = game_functions.add_genre(name)

        if success:
            genre_entry.delete(0, "end")
            refresh_genre_list(select_name=name)
            messagebox.showinfo("操作成功", message)
        else:
            messagebox.showwarning("無法新增", message)

    def rename_selected_genre():
        old_name = get_selected_genre()

        if old_name is None:
            return

        new_name = genre_entry.get().strip()

        success, message = game_functions.rename_genre(
            old_name,
            new_name
        )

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

    def delete_selected_genre():
        name = get_selected_genre()

        if name is None:
            return

        confirm = messagebox.askyesno(
            "確認刪除",
            f"確定要刪除類型「{name}」嗎？",
            parent=window
        )

        if not confirm:
            return

        success, message = game_functions.delete_genre(name)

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

    def put_selected_into_entry(event=None):
        name = get_selected_genre()

        if name is None:
            return

        genre_entry.delete(0, "end")
        genre_entry.insert(0, name)

    genre_listbox.bind(
        "<<ListboxSelect>>",
        lambda event: (
            genre_entry.delete(0, "end"),
            genre_entry.insert(
                0,
                genre_listbox.get(genre_listbox.curselection()[0])
            ) if genre_listbox.curselection() else None
        )
    )

    button_row = tk.Frame(
        panel, bg=COLORS["panel"]
    )
    button_row.pack(fill="x", pady=(15, 0))

    make_button(
        button_row,
        "+ 新增類型",
        add_new_genre,
        COLORS["primary"]
    ).pack(side="left", expand=True, fill="x", padx=(0, 5))

    make_button(
        button_row,
        "修改名稱",
        rename_selected_genre,
        COLORS["success"]
    ).pack(side="left", expand=True, fill="x", padx=5)

    make_button(
        button_row,
        "刪除類型",
        delete_selected_genre,
        COLORS["danger"]
    ).pack(side="left", expand=True, fill="x", padx=(5, 0))

    make_label(
        content,
        f"目前共有 {len(game_functions.get_genres())} 種遊戲類型",
        9,
        COLORS["muted"],
        False,
        COLORS["background"]
    ).pack(anchor="w", pady=(12, 0))


# ==================================================
# 重新繪製頁面
# ==================================================

def render_page():

    for widget in content.winfo_children():
        if widget is not stats_frame:
            widget.destroy()

    stat_cards.clear()

    for name, button in nav_buttons.items():
        button.config(
            bg=COLORS["primary"] if name == current_page
            else COLORS["sidebar"],
            fg=COLORS["white"] if name == current_page
            else COLORS["muted"]
        )

    titles = {
        "總覽": "遊戲總覽",
        "全部遊戲": "我的遊戲收藏",
        "遊玩中": "正在遊玩的遊戲",
        "已完成": "已完成的遊戲",
        "尚未遊玩": "尚未遊玩的遊戲",
        "類型管理": "遊戲類型管理"
    }

    subtitles = {
        "總覽": "管理你的遊戲收藏與遊玩進度",
        "全部遊戲": "查看、搜尋及管理所有遊戲",
        "遊玩中": "查看目前正在遊玩的遊戲",
        "已完成": "查看已經完成的遊戲",
        "尚未遊玩": "查看還沒開始遊玩的遊戲",
        "類型管理": "管理你的遊戲分類"
    }

    header_title.config(text=titles.get(current_page, current_page))
    header_subtitle.config(
        text=subtitles.get(current_page, "")
    )

    if current_page == "總覽":

        build_statistics()

        make_label(
            content,
            "最近收藏的遊戲",
            15,
            COLORS["white"],
            True,
            COLORS["background"]
        ).pack(anchor="w", pady=(0, 12))

        games = list(reversed(game_functions.games))[:6]

        preview_frame = tk.Frame(
            content, bg=COLORS["background"]
        )
        preview_frame.pack(fill="both", expand=True)

        for column in range(3):
            preview_frame.columnconfigure(column, weight=1)

        if not games:
            make_label(
                preview_frame,
                "目前還沒有遊戲，先新增你的第一款遊戲吧！",
                11,
                COLORS["muted"],
                False,
                COLORS["background"]
            ).grid(
                row=0,
                column=0,
                columnspan=3,
                pady=40
            )

        for index, game in enumerate(games):
            card = create_game_card(preview_frame, game)
            card.grid(
                row=index // 3,
                column=index % 3,
                sticky="nsew",
                padx=7,
                pady=7
            )

        make_button(
            content,
            "查看全部遊戲",
            lambda: navigate("全部遊戲"),
            COLORS["primary"]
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
