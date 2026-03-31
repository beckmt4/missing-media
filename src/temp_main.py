    # Find missing episodes
    missing = {}
    for season_num, episode_count in tmdb_seasons.items():
        local_episodes = local_seasons.get(season_num, set())
        missing_in_season = []
        for ep_num in range(1, episode_count + 1):
            if ep_num not in local_episodes:
                missing_in_season.append(ep_num)
        if missing_in_season:
            missing[season_num] = missing_in_season
