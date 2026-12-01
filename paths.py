import os
from pathlib import Path


def get_default_data_dir() -> Path:
    """取得預設的使用者資料儲存目錄（優先使用 Windows 的 AppData\Local）。"""
    local_app_data = os.getenv("LOCALAPPDATA")

    if local_app_data:
        return Path(local_app_data) / "MyGameLibrary"

    # 若非 Windows 環境（如 Linux / macOS）的備案路徑
    return Path.home() / ".my_game_library"


class AppPaths:
    """集中管理應用程式所需的所有資料夾與檔案路徑。"""

    def __init__(self, base_dir: Path | None = None):
        # 若外部有指定資料夾（例如自動化測試時），就用指定的；否則用預設 AppData
        self.base_dir = Path(base_dir) if base_dir else get_default_data_dir()

        self.games_json = self.base_dir / "games.json"
        self.games_tmp = self.base_dir / "games.tmp"

        self.genres_json = self.base_dir / "genres.json"
        self.genres_tmp = self.base_dir / "genres.tmp"

        self.covers_dir = self.base_dir / "covers"

    def ensure_directories(self) -> None:
        """確保主資料夾與封面資料夾都已建立。"""
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.covers_dir.mkdir(parents=True, exist_ok=True)