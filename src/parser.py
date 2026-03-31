from pathlib import Path
from typing import Dict, Optional, List
import guessit

class MediaParser:
    """Parses media filenames to extract metadata"""
    
    def parse_filename(self, file_path: Path) -> Dict:
        """
        Parse a media filename using guessit
        
        Args:
            file_path: Path to the media file
            
        Returns:
            Dictionary containing parsed metadata
        """
        result = guessit.guessit(str(file_path.name))
        return dict(result)
    
    def parse_tv_episode(self, file_path: Path) -> Optional[Dict]:
        """
        Parse TV episode filename
        
        Args:
            file_path: Path to the episode file
            
        Returns:
            Dictionary with show name, season, episode numbers, or None if not a TV episode
        """
        parsed = self.parse_filename(file_path)
        
        if parsed.get('type') != 'episode':
            return None
        
        return {
            'title': parsed.get('title', 'Unknown'),
            'season': parsed.get('season', 0),
            'episode': parsed.get('episode', 0),
            'file_path': file_path
        }
    
    def parse_movie(self, file_path: Path) -> Optional[Dict]:
        """
        Parse movie filename
        
        Args:
            file_path: Path to the movie file
            
        Returns:
            Dictionary with movie title and year, or None if not a movie
        """
        parsed = self.parse_filename(file_path)
        
        if parsed.get('type') not in ['movie', None]:
            return None
        
        return {
            'title': parsed.get('title', 'Unknown'),
            'year': parsed.get('year'),
            'file_path': file_path
        }
    
    def get_episodes_by_season(self, episodes: list) -> Dict[int, list]:
        """
        Organize episodes by season
        
        Args:
            episodes: List of parsed episode dictionaries
            
        Returns:
            Dictionary mapping season numbers to lists of episode numbers
        """
        seasons = {}
        for ep in episodes:
            season = ep.get('season', 0)
            episode = ep.get('episode', 0)
            
            if season not in seasons:
                seasons[season] = []
            
            # Handle multi-episode files (episode can be a list or single int)
            if isinstance(episode, list):
                seasons[season].extend(episode)
            else:
                seasons[season].append(episode)
        
        # Sort and deduplicate episode numbers within each season
        for season in seasons:
            seasons[season] = sorted(set(seasons[season]))
        
        return seasons
    
    def find_duplicates(self, episodes: list) -> Dict[str, List[Path]]:
        """
        Find duplicate episodes (same season/episode with multiple files)
        
        Args:
            episodes: List of parsed episode dictionaries
            
        Returns:
            Dictionary mapping "S##E##" to list of file paths
        """
        duplicates = {}
        episode_map = {}
        
        for ep in episodes:
            season = ep.get('season', 0)
            episode = ep.get('episode', 0)
            file_path = ep.get('file_path')
            
            # Handle multi-episode files
            episodes_list = [episode] if not isinstance(episode, list) else episode
            
            for ep_num in episodes_list:
                key = f"S{season:02d}E{ep_num:02d}"
                
                if key not in episode_map:
                    episode_map[key] = []
                
                episode_map[key].append(file_path)
        
        # Find entries with multiple files
        for key, files in episode_map.items():
            if len(files) > 1:
                duplicates[key] = files
        
        return duplicates
