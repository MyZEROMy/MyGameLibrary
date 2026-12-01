from paths import AppPaths
from game_service import GameService


def test_add_and_delete_game(tmp_path):
    """測試案例 1：新增正常遊戲後再刪除，確認數量正確變動。"""
    paths = AppPaths(base_dir=tmp_path)
    service = GameService(paths)
    service.load_all()

    ok, _ = service.add_game("薩爾達傳說", "動作", "遊玩中")
    assert ok is True
    assert len(service.games) == 1

    game_id = service.games[0]["id"]
    del_ok, _ = service.delete_game(game_id)
    assert del_ok is True
    assert len(service.games) == 0


def test_data_persistence_after_reload(tmp_path):
    """測試案例 2：模擬重新開啟程式，確認資料有成功保存。"""
    paths = AppPaths(base_dir=tmp_path)

    service1 = GameService(paths)
    service1.load_all()
    service1.add_game("艾爾登法環", "動作", "已完成")

    service2 = GameService(paths)
    load_ok, _ = service2.load_all()

    assert load_ok is True
    assert len(service2.games) == 1
    assert service2.games[0]["name"] == "艾爾登法環"


def test_add_invalid_game_rejected(tmp_path):
    """測試案例 3（防呆）：空白遊戲名稱應該被拒絕新增。"""
    paths = AppPaths(base_dir=tmp_path)
    service = GameService(paths)
    service.load_all()

    ok, _ = service.add_game("   ", "動作", "尚未遊玩")
    assert ok is False
    assert len(service.games) == 0


def test_rename_genre_updates_related_games(tmp_path):
    """測試案例 4：將 RPG 類型改名為動作，使用該類型的遊戲應同步更新。"""
    paths = AppPaths(base_dir=tmp_path)
    service = GameService(paths)
    service.load_all()

    service.add_genre("RPG")
    service.add_game("勇者鬥惡龍", "RPG", "尚未遊玩")

    ok, _ = service.rename_genre("RPG", "動作")
    assert ok is True
    assert "動作" in service.get_genres()
    assert "RPG" not in service.get_genres()
    assert service.games[0]["genre"] == "動作"


def test_insertion_order_and_name_sorting(tmp_path):
    """測試案例 5：依序建立 Z、A、C，確認各自擁有獨立 ID、保留新增順序，且查詢能正確排序。"""
    paths = AppPaths(base_dir=tmp_path)
    service = GameService(paths)
    service.load_all()

    for title in ["Z", "A", "C"]:
        service.add_game(title, "策略", "尚未遊玩")

    # 1. 確認原始清單保持新增順序，且 3 個 ID 都不重複
    assert [g["name"] for g in service.games] == ["Z", "A", "C"]
    ids = {g["id"] for g in service.games}
    assert len(ids) == 3

    # 2. 確認透過 query_games 排序後會變成 A, C, Z
    sorted_games = service.query_games(sort_by="name")
    assert [g["name"] for g in sorted_games] == ["A", "C", "Z"]


def test_corrupted_json_handled_safely(tmp_path):
    """測試案例 6（防呆）：當 games.json 內容損毀時，應安全回傳 False 而不崩潰。"""
    paths = AppPaths(base_dir=tmp_path)
    paths.ensure_directories()

    # 故意寫入不合法的損毀 JSON 字串
    paths.games_json.write_text("{這不是合法的JSON格式", encoding="utf-8")

    service = GameService(paths)
    ok, msg = service.load_all()

    assert ok is False
    assert "損毀" in msg