import requests
from src.config import Config
from typing import Optional, Dict, List

class TMDBClient:
    """Client for interacting with TMDB API"""
    
    BASE_URL = "https://api.themoviedb.org/3"
    
    def __init__(self):
        self.api_key = Config.TMDB_API_KEY
    
    def search_tv_show(self, name: str) -> Optional[Dict]:
        """
        Search for a TV show by name
        
        Args:
            name: TV show name
            
        Returns:
            TV show data or None if not found
        """
        try:
            # Clean show name - remove year in parentheses
            clean_name = name.split('(')[0].strip()
            
            url = f"{self.BASE_URL}/search/tv"
            params = {
                'api_key': self.api_key,
                'query': clean_name
            }
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            results = data.get('results', [])
            
            if results:
                return results[0]
            return None
        except Exception as e:
            print(f"Error searching for TV show '{name}': {e}")
            return None
    
    def get_tv_show_details(self, show_id: int) -> Optional[Dict]:
        """
        Get detailed information about a TV show
        
        Args:
            show_id: TMDB show ID
            
        Returns:
            Detailed show information
        """
        try:
            url = f"{self.BASE_URL}/tv/{show_id}"
            params = {'api_key': self.api_key}
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            print(f"Error getting TV show details for ID {show_id}: {e}")
            return None
    
    def get_all_episodes(self, show_id: int) -> Dict[int, int]:
        """
        Get episode counts for all seasons of a show
        
        Args:
            show_id: TMDB show ID
            
        Returns:
            Dictionary mapping season numbers to episode counts
        """
        show_details = self.get_tv_show_details(show_id)
        if not show_details:
            return {}
        
        seasons = {}
        for season in show_details.get('seasons', []):
            season_num = season.get('season_number', 0)
            episode_count = season.get('episode_count', 0)
            seasons[season_num] = episode_count
        
        return seasons
    
    def search_movie(self, title: str, year: Optional[int] = None) -> Optional[Dict]:
        """
        Search for a movie by title and optional year
        
        Args:
            title: Movie title
            year: Release year (optional)
            
        Returns:
            Movie data or None if not found
        """
        try:
            url = f"{self.BASE_URL}/search/movie"
            params = {
                'api_key': self.api_key,
                'query': title
            }
            if year:
                params['year'] = year
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            results = data.get('results', [])
            
            if results:
                return results[0]
            return None
        except Exception as e:
            print(f"Error searching for movie '{title}': {e}")
            return None
