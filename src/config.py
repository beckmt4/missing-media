import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """"Application configuration"""
    
    TMDB_API_KEY = os.getenv('TMDB_API_KEY', '')
    # Legacy single paths (for backward compatibility)
    TV_SHOWS_PATH = os.getenv('TV_SHOWS_PATH', '')
    MOVIES_PATH = os.getenv('MOVIES_PATH', '')
    # New multiple paths
    TV_SHOWS_PATHS_STR = os.getenv('TV_SHOWS_PATHS', '')
    MOVIES_PATHS_STR = os.getenv('MOVIES_PATHS', '')
    REPORT_FORMAT = os.getenv('REPORT_FORMAT', 'console')
    
    # Parse paths into lists
    @property
    def tv_shows_paths(self):
        if self.TV_SHOWS_PATHS_STR:
            return [p.strip() for p in self.TV_SHOWS_PATHS_STR.split(',') if p.strip()]
        elif self.TV_SHOWS_PATH:
            return [self.TV_SHOWS_PATH]
        return []
    
    @property
    def movies_paths(self):
        if self.MOVIES_PATHS_STR:
            return [p.strip() for p in self.MOVIES_PATHS_STR.split(',') if p.strip()]
        elif self.MOVIES_PATH:
            return [self.MOVIES_PATH]
        return []
    
    # Supported video file extensions
    VIDEO_EXTENSIONS = {'.mkv', '.mp4', '.avi', '.mov', '.wmv', '.flv', '.m4v'}
    
    @classmethod
    def validate(cls):
        """"Validate configuration"""
        if not cls.TMDB_API_KEY:
            raise ValueError("TMDB_API_KEY not set in .env file")
        if not cls.tv_shows_paths and not cls.movies_paths:
            raise ValueError("At least one media path must be set")
        return True
