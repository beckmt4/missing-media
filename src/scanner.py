import os
from pathlib import Path
from typing import List, Dict
from src.config import Config

class MediaScanner:
    """"Scans directories for media files"""
    
    def __init__(self):
        self.video_extensions = Config.VIDEO_EXTENSIONS
    
    def scan_directory(self, path: str) -> List[Path]:
        """
        Scan a directory for video files
        
        Args:
            path: Directory path to scan
            
        Returns:
            List of Path objects for video files
        """
        if not os.path.exists(path):
            print(f"Warning: Path does not exist: {path}")
            return []
        
        video_files = []
        for root, dirs, files in os.walk(path):
            for file in files:
                file_path = Path(root) / file
                if file_path.suffix.lower() in self.video_extensions:
                    video_files.append(file_path)
        
        return video_files
    
    def scan_tv_shows(self, paths: List[str]) -> Dict[str, List[Path]]:
        """
        Scan TV shows directories and organize by show name
        
        Args:
            paths: List of directory paths to scan
            
        Returns:
            Dictionary mapping show names to lists of episode files
        """
        if not paths:
            return {}
        
        shows = {}
        for path in paths:
            files = self.scan_directory(path)
            
            # Organize files by show (assuming each show has its own directory)
            for file in files:
                # Get the show name from directory structure relative to each path
                try:
                    show_dir = file.relative_to(path).parts[0]
                    if show_dir not in shows:
                        shows[show_dir] = []
                    shows[show_dir].append(file)
                except ValueError:
                    # File might not be under the path, skip
                    continue
        
        return shows
    
    def scan_movies(self, paths: List[str]) -> List[Path]:
        """
        Scan movies directories
        
        Args:
            paths: List of directory paths to scan
            
        Returns:
            List of movie files
        """
        if not paths:
            return []
        
        all_movies = []
        for path in paths:
            movies = self.scan_directory(path)
            all_movies.extend(movies)
        
        return all_movies
