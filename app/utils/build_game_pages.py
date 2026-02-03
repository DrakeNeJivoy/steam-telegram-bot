def build_game_pages(games: list, page: int):
    pagesize = 5

    total_pages = (len(games) - 1) // pagesize + 1

    start = page * pagesize
    end = start + pagesize

    page_games = games[start:end]

    text = "\n\n".join(
        f"🎮 Игра: {game['game_name']}\n"
        f"🕓 Наиграно: {round(game['playtime'],2)} часов\n"
        + (
        f"💫 За последние 2 недели: {game['playtime_2weeks']} минут"
        if game['playtime_2weeks'] is not None else ""
        )
        for game in page_games
    )

    footer = f"\n\n📄 Страница {page + 1}/{total_pages}"

    return text + footer, total_pages
