
import json
import sys
from pathlib import Path


# ==================================================
# 路徑設定
# ==================================================

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

JSON_PATH = BASE_DIR / "games.json"
TEMP_PATH = BASE_DIR / "games.tmp"

GENRE_PATH = BASE_DIR / "genres.json"
GENRE_TEMP_PATH = BASE_DIR / "genres.tmp"

COVER_DIR = BASE_DIR / "covers"


# ==================================================
# 共用 JSON 儲存工具
# ==================================================

def write_json(path, temp_path, data):
    """先寫入暫存檔，再取代正式 JSON 檔案。"""

    try:
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

        temp_path.replace(path)
        return True

    except OSError as e:
        print("JSON 儲存失敗！")
        print("錯誤原因：", e)

        try:
            if temp_path.exists():
                temp_path.unlink()
        except OSError:
            print("暫存檔清理失敗！")

        return False


# ==================================================
# 資料驗證
# ==================================================

def validate_game(game):

    required_keys = {"name", "genre", "status"}

    if not isinstance(game, dict):
        return False

    if not required_keys.issubset(game):
        return False

    if not isinstance(game["name"], str) or not game["name"].strip():
        return False

    if not isinstance(game["genre"], str) or not game["genre"].strip():
        return False

    if not isinstance(game["status"], str):
        return False

    if game["status"] not in ["尚未遊玩", "遊玩中", "已完成"]:
        return False

    if not isinstance(game.get("cover", ""), str):
        return False

    if not isinstance(game.get("description", ""), str):
        return False

    return True


# ==================================================
# 載入遊戲資料
# ==================================================

def load_games():

    if not JSON_PATH.exists():
        print("找不到 JSON 檔案，準備建立新檔案！")

        if not write_json(JSON_PATH, TEMP_PATH, []):
            return None

    try:
        with open(JSON_PATH, "r", encoding="utf-8") as file:
            loaded_games = json.load(file)

        if not isinstance(loaded_games, list):
            raise ValueError("遊戲資料格式錯誤！")

        for game in loaded_games:

            if not isinstance(game, dict):
                raise ValueError("遊戲資料內容不合法！")

            game.setdefault("cover", "")
            game.setdefault("description", "")

            if not validate_game(game):
                raise ValueError("遊戲資料內容不合法！")

        return loaded_games

    except json.JSONDecodeError:
        print("JSON 檔案格式不合法！")
        print("請修復 games.json 後重新啟動程式！")
        return None

    except ValueError as e:
        print(e)
        print("遊戲資料不合法，請修復 games.json！")
        return None

    except OSError as e:
        print("讀取 JSON 檔案失敗！")
        print("錯誤原因：", e)
        return None


games = load_games()


# ==================================================
# 遊戲類型管理
# ==================================================

def load_genres():
    """
    載入 genres.json。

    如果第一次使用、檔案不存在，
    就從現有 games.json 收集不重複的類型。
    """

    if not GENRE_PATH.exists():

        initial_genres = []

        if games is not None:
            for game in games:
                genre = game["genre"].strip()

                if genre and genre.casefold() not in [
                    item.casefold() for item in initial_genres
                ]:
                    initial_genres.append(genre)

        if not write_json(
            GENRE_PATH,
            GENRE_TEMP_PATH,
            initial_genres
        ):
            print("建立 genres.json 失敗！")
            return None

        print("已根據現有遊戲建立 genres.json！")
        return initial_genres

    try:
        with open(GENRE_PATH, "r", encoding="utf-8") as file:
            loaded_genres = json.load(file)

        if not isinstance(loaded_genres, list):
            raise ValueError("遊戲類型資料格式錯誤！")

        cleaned_genres = []
        seen = set()

        for genre in loaded_genres:

            if not isinstance(genre, str) or not genre.strip():
                raise ValueError("遊戲類型資料內容不合法！")

            genre = genre.strip()
            key = genre.casefold()

            if key not in seen:
                cleaned_genres.append(genre)
                seen.add(key)

        return cleaned_genres

    except json.JSONDecodeError:
        print("genres.json 格式錯誤！")
        print("請修復 genres.json 後重新啟動程式！")
        return None

    except ValueError as e:
        print(e)
        return None

    except OSError as e:
        print("讀取 genres.json 失敗！")
        print("錯誤原因：", e)
        return None


genres = load_genres()


def save_genres(genre_list=None):

    if genre_list is None:
        genre_list = genres

    if genre_list is None:
        return False

    return write_json(
        GENRE_PATH,
        GENRE_TEMP_PATH,
        genre_list
    )


def get_genres():
    """取得類型清單副本。"""

    if genres is None:
        return []

    return genres.copy()


def add_genre(name, genre_list=None):
    """新增遊戲類型，成功回傳 True。"""

    if genre_list is None:
        genre_list = genres

    if genre_list is None:
        return False, "遊戲類型資料尚未載入！"

    if not isinstance(name, str):
        return False, "類型名稱必須是文字！"

    name = name.strip()

    if not name:
        return False, "類型名稱不能空白！"

    if any(item.casefold() == name.casefold() for item in genre_list):
        return False, "這個遊戲類型已經存在！"

    genre_list.append(name)

    if save_genres(genre_list):
        return True, "新增類型成功！"

    genre_list.pop()
    return False, "儲存失敗，新增類型已取消！"


def rename_genre(
    old_name,
    new_name,
    genre_list=None,
    game_list=None
):
    """修改類型名稱，並同步更新使用該類型的遊戲。"""

    if genre_list is None:
        genre_list = genres

    if game_list is None:
        game_list = games

    if genre_list is None or game_list is None:
        return False, "遊戲或類型資料尚未載入！"

    if not isinstance(new_name, str):
        return False, "新類型名稱必須是文字！"

    new_name = new_name.strip()

    if not new_name:
        return False, "新類型名稱不能空白！"

    old_index = None

    for index, genre in enumerate(genre_list):
        if genre.casefold() == old_name.casefold():
            old_index = index
            break

    if old_index is None:
        return False, "找不到原本的類型！"

    if any(
        genre.casefold() == new_name.casefold()
        and index != old_index
        for index, genre in enumerate(genre_list)
    ):
        return False, "新類型名稱已經存在！"

    old_genres = genre_list.copy()
    old_games = [game.copy() for game in game_list]

    actual_old_name = genre_list[old_index]

    if actual_old_name == new_name:
        return False, "新名稱與原本名稱相同！"

    genre_list[old_index] = new_name

    for game in game_list:
        if game["genre"].casefold() == actual_old_name.casefold():
            game["genre"] = new_name

    # 先儲存遊戲資料
    if not save_games(game_list):
        genre_list[:] = old_genres
        game_list[:] = old_games
        return False, "遊戲資料儲存失敗，修改已取消！"

    # 再儲存類型資料
    if not save_genres(genre_list):

        genre_list[:] = old_genres
        game_list[:] = old_games

        # 嘗試將遊戲資料恢復成修改前的內容
        if not save_games(game_list):
            return False, "類型儲存失敗，且遊戲資料回復失敗，請檢查 games.json！"

        return False, "類型儲存失敗，修改已取消！"

    return True, "類型修改成功！"


def delete_genre(name, genre_list=None, game_list=None):
    """刪除沒有被任何遊戲使用的類型。"""

    if genre_list is None:
        genre_list = genres

    if game_list is None:
        game_list = games

    if genre_list is None or game_list is None:
        return False, "遊戲或類型資料尚未載入！"

    target_index = None

    for index, genre in enumerate(genre_list):
        if genre.casefold() == name.casefold():
            target_index = index
            break

    if target_index is None:
        return False, "找不到這個遊戲類型！"

    actual_name = genre_list[target_index]

    for game in game_list:
        if game["genre"].casefold() == actual_name.casefold():
            return False, "這個類型仍有遊戲使用，請先修改那些遊戲的類型！"

    deleted_genre = genre_list.pop(target_index)

    if save_genres(genre_list):
        return True, "類型刪除成功！"

    genre_list.insert(target_index, deleted_genre)
    return False, "儲存失敗，刪除類型已取消！"


# ==================================================
# 顯示遊戲
# ==================================================

def show_games(game_list):

    if not game_list:
        print("目前沒有遊戲！")
        return

    for i, game in enumerate(game_list):

        print(i + 1, "遊戲名稱：", game["name"])
        print("遊戲類型：", game["genre"])
        print("遊玩狀態：", game["status"])
        print("遊戲介紹：", game.get("description", ""))
        print("遊戲封面：", game.get("cover", ""))
        print("----------------")


def show_game_names(game_list):

    if not game_list:
        print("目前沒有遊戲！")
        return

    for i, game in enumerate(game_list):
        print(i + 1, game["name"])


# ==================================================
# 儲存遊戲資料
# ==================================================

def save_games(game_list):

    return write_json(
        JSON_PATH,
        TEMP_PATH,
        game_list
    )


# ==================================================
# 搜尋遊戲
# ==================================================

def search_games(keyword, game_list):

    found = False

    if not keyword.strip():
        return False

    for game in game_list:

        if keyword.lower() in game["name"].lower():

            if not found:
                print("找到了!")

            found = True

            print("遊戲名稱：", game["name"])
            print("遊戲類型：", game["genre"])
            print("遊玩狀態：", game["status"])

    return found


# ==================================================
# 新增遊戲
# ==================================================

def add_game(
    name,
    genre,
    status,
    game_list,
    cover="",
    description=""
):

    new_game = {
        "name": name,
        "genre": genre,
        "status": status,
        "cover": cover,
        "description": description
    }

    if not validate_game(new_game):
        print("遊戲資料不合法，無法新增！")
        return False

    game_list.append(new_game)

    if save_games(game_list):
        return True

    game_list.pop()
    return False


# ==================================================
# 刪除遊戲
# ==================================================

def delete_game(index, game_list):

    if not game_list:
        raise ValueError("目前沒有遊戲！")

    if index < 1 or index > len(game_list):
        raise ValueError("找不到這個遊戲編號！")

    deleted_game = game_list.pop(index - 1)

    if save_games(game_list):
        return True

    game_list.insert(index - 1, deleted_game)
    return False


# ==================================================
# 遊戲數量與名稱
# ==================================================

def get_game_count(game_list):
    return len(game_list)


def get_game_names(game_list):

    names = []

    for game in game_list:
        names.append(game["name"])

    return names


# ==================================================
# 修改遊戲
# ==================================================

def edit_game(
    index,
    new_name,
    new_genre,
    new_status,
    game_list,
    cover=None,
    description=None
):

    if not game_list:
        raise ValueError("目前沒有遊戲！")

    if index < 1 or index > len(game_list):
        raise ValueError("找不到這個遊戲編號！")

    new_game = {
        "name": new_name,
        "genre": new_genre,
        "status": new_status
    }

    if not validate_game(new_game):
        print("遊戲資料不合法，無法修改！")
        return False

    old_game = game_list[index - 1].copy()

    game_list[index - 1]["name"] = new_name
    game_list[index - 1]["genre"] = new_genre
    game_list[index - 1]["status"] = new_status

    if cover is not None:
        game_list[index - 1]["cover"] = cover

    if description is not None:
        game_list[index - 1]["description"] = description

    if save_games(game_list):
        return True

    game_list[index - 1] = old_game
    return False


# ==================================================
# 狀態轉換
# ==================================================

def convert_status(status):

    if status == "1":
        return "尚未遊玩"

    elif status == "2":
        return "遊玩中"

    elif status == "3":
        return "已完成"

    else:
        raise ValueError("無效的遊玩狀態！")


# ==================================================
# 遊戲類型篩選
# ==================================================

def filter_games_by_genre(genre, game_list):

    if not genre.strip():
        return []

    results = []

    for game in game_list:

        if game["genre"].lower() == genre.lower():
            results.append(game)

    return results


# ==================================================
# 遊戲排序
# ==================================================

def sort_games(game_list, sort_key="name", reverse=False):

    allowed_keys = {"name", "genre", "status"}

    if sort_key not in allowed_keys:
        raise ValueError("不支援的排序欄位！")

    sorted_games = sorted(
        game_list,
        key=lambda game: game[sort_key],
        reverse=reverse
    )

    return sorted_games


def sort_games_by_name_length(game_list, reverse=False):

    sorted_games = sorted(
        game_list,
        key=lambda game: len(game["name"]),
        reverse=reverse
    )

    return sorted_games
