import game_functions

if game_functions.games is None:
    print("遊戲資料載入失敗，請檢查 games.json！")
    raise SystemExit


def input_search_keyword():
    while True:
        keyword = input("請輸入要搜尋的遊戲名稱：").strip()

        if keyword:
            return keyword

        print("搜尋內容不能空白，請重新輸入！")


def input_required_text(message):
    while True:
        value = input(message).strip()

        if value:
            return value

        print("這個欄位不能空白，請重新輸入！")


def input_game_status():
    while True:
        status = input("請選擇遊玩狀態 (1:尚未遊玩 2:遊玩中 3:已完成)：").strip()

        try:
            return game_functions.convert_status(status)
        except ValueError as e:
            print(e)
            print("請重新輸入！")


def main():
    print("============================")
    print("         My Game Library")
    print("============================")

    while True:
        print("============================")
        print("1. 查看遊戲")
        print("2. 新增遊戲")
        print("3. 刪除遊戲")
        print("4. 離開程式")
        print("5. 搜尋遊戲")
        print("6. 修改遊戲資料")
        print("7. 按遊戲類型篩選")
        print("8. 按遊戲名稱排序")

        choice = input("請選擇：")

        if choice == "1":
            game_functions.show_games(game_functions.games)
        elif choice == "2":
            name = input_required_text("請輸入你的遊戲名稱：")
            genre = input_required_text("請輸入遊戲類型：")
            status = input_game_status()
            result = game_functions.add_game(name, genre, status, game_functions.games)

            if result:
                print("新增成功！")
            else:
                print("新增失敗，遊戲資料沒有儲存！")
            count = game_functions.get_game_count(game_functions.games)
            print("目前共有", count, "款遊戲")
        elif choice == "3":
            if not game_functions.games:
                print("目前沒有遊戲！")
            else:
                game_functions.show_game_names(game_functions.games)
                try:
                    index = int(input("請輸入要刪除的遊戲編號:"))
                except ValueError:
                    print("請輸入數字！")
                else:
                    try:
                        result = game_functions.delete_game(index, game_functions.games)
                        if result:
                            print("刪除成功！")
                        else:
                            print("刪除失敗，遊戲資料已恢復！")
                        count = game_functions.get_game_count(game_functions.games)
                        print("目前共有", count, "款遊戲")
                    except ValueError as e:
                        print("輸入錯誤：", e)
        elif choice == "4":
            print("程式結束")
            break
        elif choice == "5":
            keyword = input_search_keyword()
            found = game_functions.search_games(keyword, game_functions.games)

            if not found:
                print("找不到這款遊戲")
        elif choice == "6":
            if not game_functions.games:
                print("目前沒有遊戲！")
            else:
                game_functions.show_game_names(game_functions.games)
                try:
                    index = int(input("請輸入要修改的遊戲編號:"))
                except ValueError:
                    print("請輸入數字！")
                else:
                    try:
                        new_name = input_required_text("請輸入新的遊戲名稱：")
                        new_genre = input_required_text("請輸入新的遊戲類型：")
                        new_status = input_game_status()
                        result = game_functions.edit_game(
                            index, new_name, new_genre, new_status, game_functions.games
                        )
                        if result:
                            print("修改成功！")
                        else:
                            print("修改失敗，遊戲資料已恢復！")
                    except ValueError as e:
                        print("輸入錯誤：", e)
        elif choice == "7":
            genre = input_required_text("請輸入遊戲類型：")
            results = game_functions.filter_games_by_genre(genre, game_functions.games)
            if not results:
                print("找不到符合的遊戲！")
            else:
                game_functions.show_games(results)
        elif choice == "8":
            if not game_functions.games:
                print("目前沒有遊戲，無法排序！")
                continue

            print("1. 按遊戲名稱排序")
            print("2. 按遊戲類型排序")
            print("3. 按遊玩狀態排序")
            print("4. 按遊戲名稱長度排序")
            key_choice = input("請選擇排序依據：")
            print("1. 正向排序 (A → Z)")
            print("2. 反向排序 (Z → A)")
            sort_choice = input("請選擇排序方向：")
            if sort_choice == "1":
                reverse = False
            elif sort_choice == "2":
                reverse = True
            else:
                print("無效選項！")
                continue
            if key_choice == "1":
                sorted_games = game_functions.sort_games(
                    game_functions.games, "name", reverse
                )
            elif key_choice == "2":
                sorted_games = game_functions.sort_games(
                    game_functions.games, "genre", reverse
                )
            elif key_choice == "3":
                sorted_games = game_functions.sort_games(
                    game_functions.games, "status", reverse
                )

            elif key_choice == "4":
                sorted_games = game_functions.sort_games_by_name_length(
                    game_functions.games, reverse
                )
            else:
                print("無效選項！")
                continue
            game_functions.show_games(sorted_games)


if __name__ == "__main__":
    main()
