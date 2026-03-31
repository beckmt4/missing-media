#!/usr/bin/env python3
"""
Missing Media Scanner - Main Entry Point
"""
from src.config import Config
from src.scanner import MediaScanner
from src.parser import MediaParser
from src.api_client import TMDBClient
from src.reporter import Reporter
from src.cleanup import DuplicateCleanup

def find_missing_episodes(show_name: str, files: list, tmdb_client: TMDBClient, parser: MediaParser):
    """
    Find missing episodes for a TV show
    
    Args:
        show_name: Name of the TV show directory
        files: List of episode files
        tmdb_client: TMDB API client
        parser: Media parser instance
        
    Returns:
        Dictionary with show info, missing episodes, and duplicates
    """
    # Parse all episode files
    episodes = []
    for file in files:
        parsed = parser.parse_tv_episode(file)
        if parsed:
            episodes.append(parsed)
    
    if not episodes:
        return {'missing': {}, 'duplicates': {}}
    
    # Check for duplicates
    duplicates = parser.find_duplicates(episodes)
    
    # Get episodes organized by season
    local_seasons = parser.get_episodes_by_season(episodes)
    
    # Search for the show in TMDB
    show_result = tmdb_client.search_tv_show(show_name)
    if not show_result:
        return {'missing': {}, 'duplicates': duplicates}
    
    show_id = show_result.get('id')
    
    # Get all seasons and episode counts from TMDB
    tmdb_seasons = tmdb_client.get_all_episodes(show_id)
    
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
    return {'missing': missing, 'duplicates': duplicates}

def main():
    """Main application entry point"""
    print("Missing Media Scanner")
    print("=" * 60)
    
    try:
        # Validate configuration
        Config.validate()
    except ValueError as e:
        print(f"\nConfiguration Error: {e}")
        print("\nPlease create a .env file based on .env.example")
        print("and configure your TMDB API key and media paths.")
        return
    
    # Initialize components
    scanner = MediaScanner()
    parser = MediaParser()
    tmdb_client = TMDBClient()
    reporter = Reporter()
    cleanup = DuplicateCleanup()
    
    tv_results = {}
    movie_results = {}
    all_duplicates = {}
    
    # Scan TV shows
    tv_shows_paths = Config().tv_shows_paths
    if tv_shows_paths:
        print(f"\nScanning TV shows in: {', '.join(tv_shows_paths)}")
        shows = scanner.scan_tv_shows(tv_shows_paths)
        print(f"Found {len(shows)} TV shows\n")
        
        for show_name, files in sorted(shows.items()):
            safe_name = ''.join(c for c in show_name if ord(c) < 128)
            print(f"Analyzing: {safe_name} ({len(files)} files)...")
            result = find_missing_episodes(show_name, files, tmdb_client, parser)
            tv_results[show_name] = result
            # Collect all duplicates for cleanup script
            if result.get('duplicates'):
                all_duplicates[show_name] = result['duplicates']
    
    # Scan movies
    movies_paths = Config().movies_paths
    if movies_paths:
        print(f"\n\nScanning movies in: {', '.join(movies_paths)}")
        movies = scanner.scan_movies(movies_paths)
        print(f"Found {len(movies)} movie files")
        # Movie analysis would go here
    
    # Generate report
    reporter.generate_summary(tv_results, movie_results)
    
    # Generate cleanup script if there are duplicates
    if all_duplicates:
        print("\n" + "="*60)
        print("DUPLICATE CLEANUP")
        print("="*60)
        
        # Flatten all duplicates into single dict
        flat_duplicates = {}
        for show_name, dupes in all_duplicates.items():
            for episode_key, files in dupes.items():
                flat_duplicates[f"{show_name.encode("utf-8").decode("utf-8", "ignore")} - {episode_key}"] = files
        
        cleanup_summary = cleanup.get_cleanup_summary(flat_duplicates)
        
        print(f"\nPotential cleanup summary:")
        print(f"  Duplicate file sets: {cleanup_summary['duplicate_sets']}")
        print(f"  Files to delete: {cleanup_summary['files_to_delete']}")
        print(f"  Space to free: {cleanup_summary['space_to_free_gb']:.2f} GB")
        
        # Generate cleanup script
        script_path = cleanup.generate_cleanup_script(flat_duplicates, "cleanup_duplicates.ps1")
        print(f"\nCleanup script generated: {script_path}")
        print("Review the script before running!")
    
    print("\nScan complete!")

if __name__ == '__main__':
    main()
