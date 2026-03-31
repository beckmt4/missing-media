from typing import Dict, List
from pathlib import Path
from src.safe_string import _safe_string

class Reporter:
    """"Generates reports for missing media"""
    
    def report_missing_episodes(self, show_name: str, missing: Dict[int, List[int]], duplicates: Dict = None):
        """
        Report missing episodes and duplicates for a TV show
        
        Args:
            show_name: Name of the TV show
            missing: Dictionary mapping season numbers to lists of missing episode numbers
            duplicates: Dictionary of duplicate episodes
        """
        has_missing = bool(missing)
        has_duplicates = bool(duplicates)
        
        if not has_missing and not has_duplicates:
            print(f"  [OK] {_safe_string(show_name)}: Complete, no duplicates")
            return
        
        status = []
        if has_missing:
            status.append("MISSING EPISODES")
        if has_duplicates:
            status.append("DUPLICATES")
        
        print(f"\n  [!] {_safe_string(show_name)} - {', '.join(status)}:")
        
        if has_missing:
            print(f"      Missing episodes:")
            for season, episodes in sorted(missing.items()):
                if episodes:
                    ep_ranges = self._format_episode_ranges(episodes)
                    print(f"        Season {season}: {ep_ranges}")
        
        if has_duplicates:
            print(f"      Duplicate files:")
            for episode_key, files in sorted(duplicates.items()):
                print(f"        {episode_key}: {len(files)} files")
                for file_path in files:
                    print(f"          - {file_path.name}")
    
    def _format_episode_ranges(self, episodes: List[int]) -> str:
        """
        Format episode numbers into ranges (e.g., "1-3, 5, 7-9")
        
        Args:
            episodes: List of episode numbers
            
        Returns:
            Formatted string with episode ranges
        """
        if not episodes:
            return ""
        
        episodes = sorted(episodes)
        ranges = []
        start = episodes[0]
        end = episodes[0]
        
        for ep in episodes[1:]:
            if ep == end + 1:
                end = ep
            else:
                if start == end:
                    ranges.append(str(start))
                else:
                    ranges.append(f"{start}-{end}")
                start = end = ep
        
        # Add the last range
        if start == end:
            ranges.append(str(start))
        else:
            ranges.append(f"{start}-{end}")
        
        return ", ".join(ranges)
    
    def generate_summary(self, tv_results: Dict, movie_results: Dict):
        """
        Generate overall summary report
        
        Args:
            tv_results: Dictionary of TV show results
            movie_results: Dictionary of movie results
        """
        print("\n" + "="*60)
        print("MISSING MEDIA SCAN RESULTS")
        print("="*60)
        
        if tv_results:
            print("\nTV SHOWS:")
            total_shows = len(tv_results)
            shows_with_missing = sum(1 for show in tv_results.values() if show.get('missing'))
            shows_with_dupes = sum(1 for show in tv_results.values() if show.get('duplicates'))
            
            print(f"  Scanned: {total_shows} shows")
            print(f"  With missing episodes: {shows_with_missing}")
            print(f"  With duplicate files: {shows_with_dupes}\n")
            
            for show_name, data in tv_results.items():
                self.report_missing_episodes(
                    show_name,
                    data.get('missing', {}),
                    data.get('duplicates', {})
                )
        
        if movie_results:
            print("\n\nMOVIES:")
            print(f"  Scanned: {len(movie_results)} movies")
            # Movie collection analysis would go here
        
        print("\n" + "="*60)
