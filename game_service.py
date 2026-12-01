import json
import uuid
from pathlib import Path
from paths import AppPaths

VALID_STATUSES = {"尚未遊玩", "遊玩中", "已完成"}


class GameService:
    """負責管理遊戲與類型的商業邏輯及 JSON 檔案讀寫。"""

    def __init__(self, paths: AppPaths):
        self.paths = paths
        self.games: list[dict] = []
        self.genres: list[str] = []

    # ==================================================
    # 內部工具：原子寫入與資料驗證
    # ==================================================

    def _write_json(self, path: Path, temp_path: Path, data: list) -> bool:
        """先寫入暫存檔，再原子取代正式 JSON 檔案。"""
        try:
            with open(temp_path, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
            temp_path.replace(path)
            return True
        except OSError as e:
            print(f"JSON 儲存失敗 ({path.name})：{e}")
            try:
                if temp_path.exists():
                    temp_path.unlink()
            except OSError:
                pass
            return False

    def _validate_game(self, game: dict) -> tuple[bool, str]:
        """驗證單筆遊戲資料欄位與型別是否合法。"""
        if not isinstance(game, dict):
            return False, "遊戲資料格式必須為字典！"

        required_keys = {"id", "name", "genre", "status"}
        if not required_keys.issubset(game):
            return False, "遊戲資料缺少必要欄位！"

        if not isinstance(game["id"], str) or not game["id"].strip():
            return False, "遊戲 ID 不合法！"

        if not isinstance(game["name"], str) or not game["name"].strip():
            return False, "遊戲名稱不能空白！"

        if not isinstance(game["genre"], str) or not game["genre"].strip():
            return False, "遊戲類型不能空白！"

        if game["status"] not in VALID_STATUSES:
            return False, f"無效的遊玩狀態：{game['status']}"

        if not isinstance(game.get("cover", ""), str):
            return False, "封面路徑格式錯誤！"

        if not isinstance(game.get("description", ""), str):
            return False, "遊戲介紹格式錯誤！"

        return True, ""

    # ==================================================
    # 初始化與載入資料
    # ==================================================

    def load_all(self) -> tuple[bool, str]:
        """主動載入遊戲與類型資料。"""
        self.paths.ensure_directories()

        games_ok, msg = self._load_games()
        if not games_ok:
            return False, msg

        genres_ok, msg = self._load_genres()
        if not genres_ok:
            return False, msg

        return True, "資料載入成功"

    def _load_games(self) -> tuple[bool, str]:
        if not self.paths.games_json.exists():
            if not self._write_json(self.paths.games_json, self.paths.games_tmp, []):
                return False, "無法建立初始 games.json 檔案！"
            self.games = []
            return True, ""

        try:
            with open(self.paths.games_json, "r", encoding="utf-8") as file:
                loaded = json.load(file)

            if not isinstance(loaded, list):
                return False, "games.json 格式錯誤：根節點必須是清單！"

            needs_migration = False
            for game in loaded:
                if not isinstance(game, dict):
                    return False, "games.json 內容包含非物件項目！"

                # 若為舊版資料沒有 id，自動補發並標記需要存檔
                if "id" not in game or not str(game["id"]).strip():
                    game["id"] = uuid.uuid4().hex
                    needs_migration = True

                game.setdefault("cover", "")
                game.setdefault("description", "")

                is_valid, err_msg = self._validate_game(game)
                if not is_valid:
                    return False, f"遊戲資料驗證失敗：{err_msg}"

            self.games = loaded
            if needs_migration:
                self._save_games()

            return True, ""

        except json.JSONDecodeError:
            return False, "games.json JSON 語法損毀，請檢查檔案內容！"
        except OSError as e:
            return False, f"讀取 games.json 失敗：{e}"

    def _load_genres(self) -> tuple[bool, str]:
        if not self.paths.genres_json.exists():
            initial_genres: list[str] = []
            seen: set[str] = set()

            for game in self.games:
                genre = game["genre"].strip()
                key = genre.casefold()
                if genre and key not in seen:
                    initial_genres.append(genre)
                    seen.add(key)

            if not self._write_json(
                self.paths.genres_json, self.paths.genres_tmp, initial_genres
            ):
                return False, "無法建立初始 genres.json 檔案！"

            self.genres = initial_genres
            return True, ""

        try:
            with open(self.paths.genres_json, "r", encoding="utf-8") as file:
                loaded = json.load(file)

            if not isinstance(loaded, list):
                return False, "genres.json 格式錯誤：根節點必須是清單！"

            cleaned: list[str] = []
            seen: set[str] = set()

            for item in loaded:
                if not isinstance(item, str) or not item.strip():
                    return False, "genres.json 包含空白或非文字項目！"
                genre = item.strip()
                key = genre.casefold()
                if key not in seen:
                    cleaned.append(genre)
                    seen.add(key)

            self.genres = cleaned
            return True, ""

        except json.JSONDecodeError:
            return False, "genres.json JSON 語法損毀，請檢查檔案內容！"
        except OSError as e:
            return False, f"讀取 genres.json 失敗：{e}"

    def _save_games(self) -> bool:
        return self._write_json(
            self.paths.games_json, self.paths.games_tmp, self.games
        )

    def _save_genres(self) -> bool:
        return self._write_json(
            self.paths.genres_json, self.paths.genres_tmp, self.genres
        )

    # ==================================================
    # 遊戲管理（CRUD 與查詢）
    # ==================================================

    def get_statistics(self) -> dict[str, int]:
        """計算各遊玩狀態的數量統計。"""
        return {
            "total": len(self.games),
            "playing": sum(1 for g in self.games if g["status"] == "遊玩中"),
            "completed": sum(1 for g in self.games if g["status"] == "已完成"),
            "unplayed": sum(1 for g in self.games if g["status"] == "尚未遊玩"),
        }

    def get_recent_games(self, limit: int = 6) -> list[dict]:
        """取得最近新增的遊戲清單（由新到舊）。"""
        return [game.copy() for game in reversed(self.games[-limit:])]

    def query_games(
        self,
        status: str = "",
        keyword: str = "",
        genre: str = "",
        sort_by: str = "name",
        reverse: bool = False,
    ) -> list[dict]:
        """依狀態、關鍵字、類型篩選並排序遊戲清單。"""
        results = self.games

        if status in VALID_STATUSES:
            results = [g for g in results if g["status"] == status]

        kw = keyword.strip().casefold()
        if kw:
            results = [g for g in results if kw in g["name"].casefold()]

        gn = genre.strip().casefold()
        if gn:
            results = [g for g in results if g["genre"].casefold() == gn]

        allowed_sort = {"name", "genre", "status"}
        key_field = sort_by if sort_by in allowed_sort else "name"

        sorted_results = sorted(
            results,
            key=lambda g: g.get(key_field, "").casefold(),
            reverse=reverse,
        )
        return [game.copy() for game in sorted_results]

    def add_game(
        self,
        name: str,
        genre: str,
        status: str,
        cover: str = "",
        description: str = "",
    ) -> tuple[bool, str]:
        """新增一款遊戲。"""
        new_game = {
            "id": uuid.uuid4().hex,
            "name": name.strip() if isinstance(name, str) else name,
            "genre": genre.strip() if isinstance(genre, str) else genre,
            "status": status,
            "cover": cover,
            "description": description.strip() if isinstance(description, str) else description,
        }

        is_valid, err_msg = self._validate_game(new_game)
        if not is_valid:
            return False, err_msg

        self.games.append(new_game)
        if self._save_games():
            return True, "新增遊戲成功！"

        self.games.pop()
        return False, "檔案寫入失敗，新增已取消！"

    def edit_game(
        self,
        game_id: str,
        new_name: str,
        new_genre: str,
        new_status: str,
        cover: str | None = None,
        description: str | None = None,
    ) -> tuple[bool, str]:
        """依遊戲 ID 修改遊戲資料。"""
        target_index = next(
            (i for i, g in enumerate(self.games) if g["id"] == game_id),
            None,
        )
        if target_index is None:
            return False, "找不到指定的遊戲資料！"

        old_game = self.games[target_index].copy()
        updated_game = {
            "id": game_id,
            "name": new_name.strip() if isinstance(new_name, str) else new_name,
            "genre": new_genre.strip() if isinstance(new_genre, str) else new_genre,
            "status": new_status,
            "cover": cover if cover is not None else old_game.get("cover", ""),
            "description": (
                description.strip()
                if isinstance(description, str)
                else old_game.get("description", "")
            ),
        }

        is_valid, err_msg = self._validate_game(updated_game)
        if not is_valid:
            return False, err_msg

        self.games[target_index] = updated_game
        if self._save_games():
            return True, "修改遊戲成功！"

        self.games[target_index] = old_game
        return False, "檔案寫入失敗，修改已取消！"

    def delete_game(self, game_id: str) -> tuple[bool, str]:
        """依遊戲 ID 刪除遊戲。"""
        target_index = next(
            (i for i, g in enumerate(self.games) if g["id"] == game_id),
            None,
        )
        if target_index is None:
            return False, "找不到指定的遊戲資料！"

        deleted_game = self.games.pop(target_index)
        if self._save_games():
            return True, "刪除遊戲成功！"

        self.games.insert(target_index, deleted_game)
        return False, "檔案寫入失敗，刪除已取消！"

    # ==================================================
    # 類型管理
    # ==================================================

    def get_genres(self) -> list[str]:
        return self.genres.copy()

    def add_genre(self, name: str) -> tuple[bool, str]:
        if not isinstance(name, str) or not name.strip():
            return False, "類型名稱不能空白！"

        cleaned = name.strip()
        if any(g.casefold() == cleaned.casefold() for g in self.genres):
            return False, "這個遊戲類型已經存在！"

        self.genres.append(cleaned)
        if self._save_genres():
            return True, "新增類型成功！"

        self.genres.pop()
        return False, "儲存失敗，新增類型已取消！"

    def rename_genre(self, old_name: str, new_name: str) -> tuple[bool, str]:
        if not isinstance(new_name, str) or not new_name.strip():
            return False, "新類型名稱不能空白！"

        cleaned_new = new_name.strip()
        old_index = next(
            (i for i, g in enumerate(self.genres) if g.casefold() == old_name.casefold()),
            None,
        )
        if old_index is None:
            return False, "找不到原本的類型！"

        if any(
            g.casefold() == cleaned_new.casefold() and i != old_index
            for i, g in enumerate(self.genres)
        ):
            return False, "新類型名稱已經存在！"

        actual_old = self.genres[old_index]
        if actual_old == cleaned_new:
            return False, "新名稱與原本名稱相同！"

        old_genres = self.genres.copy()
        old_games = [g.copy() for g in self.games]

        self.genres[old_index] = cleaned_new
        for game in self.games:
            if game["genre"].casefold() == actual_old.casefold():
                game["genre"] = cleaned_new

        if not self._save_games():
            self.genres[:] = old_genres
            self.games[:] = old_games
            return False, "遊戲資料儲存失敗，修改已取消！"

        if not self._save_genres():
            self.genres[:] = old_genres
            self.games[:] = old_games
            if not self._save_games():
                return False, "類型儲存失敗，且遊戲資料回復失敗，請檢查 games.json！"
            return False, "類型儲存失敗，修改已取消！"

        return True, "類型修改成功！"

    def delete_genre(self, name: str) -> tuple[bool, str]:
        target_index = next(
            (i for i, g in enumerate(self.genres) if g.casefold() == name.casefold()),
            None,
        )
        if target_index is None:
            return False, "找不到這個遊戲類型！"

        actual_name = self.genres[target_index]
        if any(g["genre"].casefold() == actual_name.casefold() for g in self.games):
            return False, "這個類型仍有遊戲使用，請先修改那些遊戲的類型！"

        deleted = self.genres.pop(target_index)
        if self._save_genres():
            return True, "類型刪除成功！"

        self.genres.insert(target_index, deleted)
        return False, "儲存失敗，刪除類型已取消！"