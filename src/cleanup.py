from pathlib import Path
from typing import Dict, List, Tuple

class DuplicateCleanup:
    """Handles automatic cleanup of duplicate media files"""
    
    # Quality ranking (higher = better)
    QUALITY_RANKS = {
        'remux': 100,
        '2160p': 90,
        '4k': 90,
        '1080p': 80,
        '720p': 60,
        '480p': 40,
        'sdtv': 20,
        'dvdrip': 15,
    }
    
    CODEC_RANKS = {
        'h265': 90,
        'hevc': 90,
        'av1': 95,
        'h264': 70,
        'x264': 70,
        'mpeg2': 30,
    }
    
    AUDIO_RANKS = {
        'atmos': 100,
        'truehd': 90,
        'dts-x': 85,
        'dts': 70,
        'ac3': 60,
        'aac': 50,
        'mp3': 40,
        'opus': 75,
    }
    
    def score_file(self, filename: str) -> int:
        """
        Score a file based on quality indicators
        
        Args:
            filename: Name of the file
            
        Returns:
            Quality score (higher is better)
        """
        name_lower = filename.lower()
        score = 50  # Base score
        
        # Check resolution/format
        for quality, rank in self.QUALITY_RANKS.items():
            if quality in name_lower:
                score += rank
        
        # Check codec
        for codec, rank in self.CODEC_RANKS.items():
            if codec in name_lower:
                score += rank
        
        # Check audio
        for audio, rank in self.AUDIO_RANKS.items():
            if audio in name_lower:
                score += rank
        
        # Penalize certain markers
        if 'sample' in name_lower or 'trailer' in name_lower:
            score -= 500
        
        return score
    
    def find_best_files(self, duplicates: Dict[str, List[Path]]) -> Dict[str, Tuple[Path, List[Path]]]:
        """
        For each duplicate set, identify the best file and files to delete
        
        Args:
            duplicates: Dictionary mapping episode key to list of file paths
            
        Returns:
            Dictionary mapping episode key to (best_file, files_to_delete)
        """
        result = {}
        
        for episode_key, files in duplicates.items():
            # Score each file
            scored_files = [(f, self.score_file(f.name)) for f in files]
            
            # Sort by score (highest first)
            scored_files.sort(key=lambda x: x[1], reverse=True)
            
            best_file = scored_files[0][0]
            files_to_delete = [f[0] for f in scored_files[1:]]
            
            result[episode_key] = (best_file, files_to_delete)
        
        return result
    
    def generate_cleanup_script(self, duplicates: Dict[str, List[Path]], output_file: str = "cleanup_duplicates.ps1"):
        """
        Generate a PowerShell cleanup script
        
        Args:
            duplicates: Dictionary of duplicate files
            output_file: Path to save the cleanup script
        """
        try:
            cleanup_data = self.find_best_files(duplicates)
            
            script_lines = [
                "# Auto-generated cleanup script for duplicate media files",
                "# Review and run at your own risk!",
                "# This script identifies and removes lower-quality duplicates",
                "",
                "$DeletedCount = 0",
                "$TotalSize = 0",
                "",
            ]
            
            for episode_key, (best_file, files_to_delete) in sorted(cleanup_data.items()):
                script_lines.append(f"# {episode_key}")
                script_lines.append(f"# KEEP: {best_file.name}")
                
                for file_path in files_to_delete:
                    try:
                        size_mb = file_path.stat().st_size / (1024 * 1024)
                        file_size = file_path.stat().st_size
                    except:
                        size_mb = 0
                        file_size = 0
                    
                    script_lines.append(f"# DELETE: {file_path.name} ({size_mb:.1f} MB)")
                    script_lines.append(f'Remove-Item -Path "{str(file_path)}" -Force')
                    script_lines.append("$DeletedCount++")
                    script_lines.append(f"$TotalSize += {file_size}")
                
                script_lines.append("")
            
            script_lines.extend([
                "Write-Host \"Cleanup complete!\"",
                "Write-Host \"Deleted $DeletedCount files\"",
                "Write-Host \"Freed $([math]::Round($TotalSize / 1GB, 2)) GB of space\"",
            ])
            
            with open(output_file, 'w') as f:
                f.write("\n".join(script_lines))
            
            return output_file
        except Exception as e:
            print(f"Error generating cleanup script: {e}")
            return None
    
    def get_cleanup_summary(self, duplicates: Dict[str, List[Path]]) -> Dict:
        """
        Get summary of potential cleanup
        
        Args:
            duplicates: Dictionary of duplicate files
            
        Returns:
            Dictionary with cleanup statistics
        """
        cleanup_data = self.find_best_files(duplicates)
        
        total_files_to_delete = 0
        total_space_to_free = 0
        
        for episode_key, (best_file, files_to_delete) in cleanup_data.items():
            total_files_to_delete += len(files_to_delete)
            try:
                total_space_to_free += sum(f.stat().st_size for f in files_to_delete)
            except:
                pass
        
        return {
            'files_to_delete': total_files_to_delete,
            'space_to_free_gb': total_space_to_free / (1024 * 1024 * 1024),
            'duplicate_sets': len(duplicates)
        }
