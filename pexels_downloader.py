#!/usr/bin/env python3
"""
Pexels Video Downloader
Automatically finds and downloads the best videos for given search terms from pexels.com

Usage:
    1. Get a free API key from https://www.pexels.com/api/
    2. Set environment variable: export PEXELS_API_KEY='your-api-key'
       Or pass it directly to the function
    3. Run: python pexels_downloader.py
"""

import os
import requests
import time
from pathlib import Path
from typing import Optional
from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass
class VideoFile:
    """Represents a single video file variant"""
    id: int
    quality: str
    file_type: str
    width: int
    height: int
    fps: Optional[float]
    link: str


@dataclass
class Video:
    """Represents a Pexels video"""
    id: int
    width: int
    height: int
    url: str
    image: str
    duration: int
    video_files: list[VideoFile]
    
    @property
    def best_file(self) -> Optional[VideoFile]:
        """Get the best quality video file (highest resolution)"""
        if not self.video_files:
            return None
        
        # Filter for MP4 files and sort by resolution (width * height)
        mp4_files = [f for f in self.video_files if f.file_type == 'video/mp4']
        if not mp4_files:
            mp4_files = self.video_files
        
        return max(mp4_files, key=lambda f: f.width * f.height)
    
    @property
    def hd_file(self) -> Optional[VideoFile]:
        """Get HD quality file (around 1080p) - good balance of quality and size"""
        if not self.video_files:
            return None
        
        mp4_files = [f for f in self.video_files if f.file_type == 'video/mp4']
        if not mp4_files:
            mp4_files = self.video_files
        
        # Prefer HD quality, fall back to best available
        hd_files = [f for f in mp4_files if f.quality == 'hd' or (f.height >= 720 and f.height <= 1080)]
        if hd_files:
            return max(hd_files, key=lambda f: f.width * f.height)
        
        return self.best_file


class PexelsDownloader:
    """Downloads videos from Pexels based on search terms"""
    
    BASE_URL = "https://api.pexels.com/videos"
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the downloader with API key
        
        Args:
            api_key: Pexels API key. If not provided, reads from PEXELS_API_KEY env var
        """
        self.api_key = api_key or os.environ.get('PEXELS_API_KEY')
        if not self.api_key:
            raise ValueError(
                "API key required. Get one free at https://www.pexels.com/api/\n"
                "Set it via: export PEXELS_API_KEY='your-key' or pass to constructor"
            )
        
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': self.api_key,
            'User-Agent': 'PexelsVideoDownloader/1.0'
        })
    
    def search_videos(
        self,
        query: str,
        orientation: Optional[str] = None,
        size: Optional[str] = None,
        per_page: int = 15
    ) -> list[Video]:
        """
        Search for videos on Pexels
        
        Args:
            query: Search term (e.g., 'fire', 'sunset beach')
            orientation: 'landscape', 'portrait', or 'square'
            size: 'large' (4K), 'medium' (Full HD), 'small' (HD)
            per_page: Number of results (max 80)
            
        Returns:
            List of Video objects
        """
        params = {
            'query': query,
            'per_page': min(per_page, 80)
        }
        
        if orientation:
            params['orientation'] = orientation
        if size:
            params['size'] = size
        
        response = self.session.get(f"{self.BASE_URL}/search", params=params)
        response.raise_for_status()
        
        data = response.json()
        videos = []
        
        for video_data in data.get('videos', []):
            video_files = [
                VideoFile(
                    id=vf.get('id', 0),
                    quality=vf.get('quality', ''),
                    file_type=vf.get('file_type', ''),
                    width=vf.get('width', 0),
                    height=vf.get('height', 0),
                    fps=vf.get('fps'),
                    link=vf.get('link', '')
                )
                for vf in video_data.get('video_files', [])
            ]
            
            video = Video(
                id=video_data.get('id', 0),
                width=video_data.get('width', 0),
                height=video_data.get('height', 0),
                url=video_data.get('url', ''),
                image=video_data.get('image', ''),
                duration=video_data.get('duration', 0),
                video_files=video_files
            )
            videos.append(video)
        
        return videos
    
    def download_video(
        self,
        video: Video,
        output_dir: Path,
        filename: Optional[str] = None,
        quality: str = 'hd'
    ) -> Optional[Path]:
        """
        Download a video file
        
        Args:
            video: Video object to download
            output_dir: Directory to save the video
            filename: Custom filename (without extension). If None, uses video ID
            quality: 'best' for highest resolution, 'hd' for ~1080p
            
        Returns:
            Path to downloaded file, or None if download failed
        """
        video_file = video.best_file if quality == 'best' else video.hd_file
        
        if not video_file or not video_file.link:
            print(f"  ⚠ No downloadable file found for video {video.id}")
            return None
        
        # Determine filename
        if not filename:
            filename = f"pexels_{video.id}"
        
        # Get extension from URL or default to mp4
        url_path = urlparse(video_file.link).path
        ext = Path(url_path).suffix or '.mp4'
        if '?' in ext:
            ext = ext.split('?')[0]
        if not ext.startswith('.'):
            ext = '.mp4'
        
        output_path = output_dir / f"{filename}{ext}"
        
        # Download the file
        try:
            response = self.session.get(video_file.link, stream=True)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            
            with open(output_path, 'wb') as f:
                downloaded = 0
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size:
                            pct = (downloaded / total_size) * 100
                            print(f"\r  Downloading: {pct:.1f}%", end='', flush=True)
            
            print(f"\r  ✓ Downloaded: {output_path.name} ({video_file.width}x{video_file.height})")
            return output_path
            
        except Exception as e:
            print(f"\n  ✗ Download failed: {e}")
            if output_path.exists():
                output_path.unlink()
            return None
    
    def download_videos_for_terms(
        self,
        search_terms: list[str],
        output_dir: str | Path = './pexels_videos',
        videos_per_term: int = 1,
        quality: str = 'hd',
        orientation: Optional[str] = None
    ) -> dict[str, list[Path]]:
        """
        Download videos for multiple search terms
        
        Args:
            search_terms: List of search queries (e.g., ['fire', 'girl angel', 'fighting'])
            output_dir: Directory to save videos
            videos_per_term: Number of videos to download per term
            quality: 'best' for highest resolution, 'hd' for ~1080p
            orientation: 'landscape', 'portrait', or 'square'
            
        Returns:
            Dict mapping search terms to list of downloaded file paths
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        results = {}
        
        for term in search_terms:
            print(f"\n{'='*50}")
            print(f"🔍 Searching: '{term}'")
            print('='*50)
            
            try:
                videos = self.search_videos(
                    query=term,
                    orientation=orientation,
                    per_page=videos_per_term * 2  # Get extra in case some fail
                )
                
                if not videos:
                    print(f"  No videos found for '{term}'")
                    results[term] = []
                    continue
                
                print(f"  Found {len(videos)} videos")
                
                downloaded_paths = []
                for i, video in enumerate(videos[:videos_per_term]):
                    # Create safe filename from search term
                    safe_term = "".join(c if c.isalnum() or c in ' -_' else '_' for c in term)
                    safe_term = safe_term.replace(' ', '_')
                    filename = f"{safe_term}_{i+1}"
                    
                    path = self.download_video(
                        video=video,
                        output_dir=output_dir,
                        filename=filename,
                        quality=quality
                    )
                    
                    if path:
                        downloaded_paths.append(path)
                    
                    # Small delay to be nice to the API
                    time.sleep(0.5)
                
                results[term] = downloaded_paths
                
            except requests.HTTPError as e:
                print(f"  ✗ API error for '{term}': {e}")
                results[term] = []
            except Exception as e:
                print(f"  ✗ Error for '{term}': {e}")
                results[term] = []
        
        return results


def main():
    """Example usage"""
    # Example search terms
    search_terms = ['fire', 'girl angel', 'fighting']
    
    print("="*60)
    print("🎬 Pexels Video Downloader")
    print("="*60)
    
    # Check for API key
    api_key = os.environ.get('PEXELS_API_KEY')
    if not api_key:
        print("\n⚠ No API key found!")
        print("\nTo use this script:")
        print("1. Get a free API key at: https://www.pexels.com/api/")
        print("2. Set it as an environment variable:")
        print("   export PEXELS_API_KEY='your-api-key-here'")
        print("3. Run the script again")
        print("\nAlternatively, edit this script and pass the key directly:")
        print("   downloader = PexelsDownloader(api_key='your-key')")
        return
    
    try:
        downloader = PexelsDownloader()
        
        results = downloader.download_videos_for_terms(
            search_terms=search_terms,
            output_dir='./pexels_videos',
            videos_per_term=1,  # Download 1 video per term
            quality='hd',       # 'hd' for 1080p, 'best' for 4K
            orientation=None    # None for any, or 'landscape'/'portrait'/'square'
        )
        
        # Summary
        print("\n" + "="*60)
        print("📊 Download Summary")
        print("="*60)
        
        total = 0
        for term, paths in results.items():
            status = f"✓ {len(paths)} video(s)" if paths else "✗ No videos"
            print(f"  '{term}': {status}")
            total += len(paths)
        
        print(f"\nTotal downloaded: {total} video(s)")
        print(f"Output directory: ./pexels_videos/")
        
    except ValueError as e:
        print(f"\n❌ Error: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        raise


if __name__ == '__main__':
    main()