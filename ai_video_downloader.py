
#!/usr/bin/env python3
"""
AI-Powered Pexels Video Downloader
Uses Google Gemini to analyze text and extract visual scenes, then downloads matching videos

Usage:
    1. Get a free Pexels API key from https://www.pexels.com/api/
    2. Get a Google AI Studio API key from https://aistudio.google.com/app/apikey
    3. Set environment variables:
       export PEXELS_API_KEY='your-pexels-key'
       export GOOGLE_API_KEY='your-google-key'
    4. Run: python ai_video_downloader.py --text "your text here"
       Or: python ai_video_downloader.py --file lyrics.txt
"""

import os
import json
import argparse
from pathlib import Path
from typing import Optional
import google.generativeai as genai
from pexels_downloader import PexelsDownloader


class SceneExtractor:
    """Uses Gemini to extract visual scenes from text"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the scene extractor with Google AI API key
        
        Args:
            api_key: Google AI Studio API key. If not provided, reads from GOOGLE_API_KEY env var
        """
        self.api_key = api_key or os.environ.get('GOOGLE_API_KEY')
        if not self.api_key:
            raise ValueError(
                "Google API key required. Get one free at https://aistudio.google.com/app/apikey\n"
                "Set it via: export GOOGLE_API_KEY='your-key' or pass to constructor"
            )
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    def extract_scenes(
        self,
        text: str,
        num_scenes: int = 10,
        orientation: Optional[str] = None
    ) -> list[str]:
        """
        Extract visual scenes from text using Gemini
        
        Args:
            text: The input text (lyrics, story, scene description, etc.)
            num_scenes: Number of scenes to extract (default 10)
            orientation: Target orientation ('landscape', 'portrait', 'square', None)
            
        Returns:
            List of search phrases optimized for Pexels video search
        """
        orientation_hint = ""
        if orientation:
            orientation_hint = f"\n- Videos should work well in {orientation} orientation"
        
        prompt = f"""Analyze the following text and extract {num_scenes} distinct visual scenes that would make compelling video footage.

For each scene, create a SHORT search phrase (2-5 words) that would find good stock video footage on Pexels.

IMPORTANT RULES:
- Each phrase should be CONCRETE and VISUAL (things you can actually film)
- Focus on ACTIONS, SETTINGS, and VISUAL ELEMENTS
- Keep phrases SHORT (2-5 words maximum)
- Avoid abstract concepts - stick to tangible, filmable scenes
- Prioritize variety - don't repeat similar scenes
- Consider emotional tone and atmosphere{orientation_hint}

EXAMPLES OF GOOD PHRASES:
- "sunset over ocean"
- "person walking alone"
- "rain on window"
- "city lights night"
- "hands holding coffee"

EXAMPLES OF BAD PHRASES:
- "feeling of loneliness" (too abstract)
- "the meaning of love" (not visual)
- "a very long and detailed scene description" (too long)

TEXT TO ANALYZE:
{text}

Return ONLY a JSON array of {num_scenes} search phrases, nothing else. Example format:
["phrase 1", "phrase 2", "phrase 3"]
"""
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Extract JSON from response (sometimes wrapped in markdown)
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            scenes = json.loads(response_text)
            
            if not isinstance(scenes, list):
                raise ValueError("Response is not a list")
            
            # Validate and clean
            scenes = [str(s).strip() for s in scenes if s][:num_scenes]
            
            if not scenes:
                raise ValueError("No scenes extracted")
            
            return scenes
            
        except json.JSONDecodeError as e:
            print(f"⚠️  Failed to parse Gemini response as JSON: {e}")
            print(f"Response was: {response_text[:200]}...")
            raise
        except Exception as e:
            print(f"⚠️  Error extracting scenes: {e}")
            raise
    
    def analyze_text_with_context(self, text: str, num_scenes: int = 10) -> dict:
        """
        Extract scenes with additional context about the text
        
        Returns:
            Dict with 'scenes', 'theme', 'mood', and 'suggested_orientation'
        """
        prompt = f"""Analyze this text and provide:
1. {num_scenes} visual scene search phrases (2-5 words each)
2. Overall theme/subject
3. Dominant mood/tone
4. Recommended video orientation (landscape/portrait/square)

TEXT:
{text}

Return ONLY valid JSON in this exact format:
{{
  "scenes": ["phrase 1", "phrase 2", ...],
  "theme": "brief theme description",
  "mood": "mood/tone",
  "suggested_orientation": "landscape"
}}
"""
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Extract JSON
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            result = json.loads(response_text)
            
            # Validate
            if 'scenes' not in result or not isinstance(result['scenes'], list):
                raise ValueError("Invalid response structure")
            
            result['scenes'] = [str(s).strip() for s in result['scenes'] if s][:num_scenes]
            
            return result
            
        except Exception as e:
            print(f"⚠️  Error in detailed analysis: {e}")
            # Fallback to simple extraction
            return {
                'scenes': self.extract_scenes(text, num_scenes),
                'theme': 'Unknown',
                'mood': 'Unknown',
                'suggested_orientation': None
            }


class AIVideoDownloader:
    """Combines scene extraction and video downloading"""
    
    def __init__(
        self,
        pexels_api_key: Optional[str] = None,
        google_api_key: Optional[str] = None
    ):
        """
        Initialize with API keys
        
        Args:
            pexels_api_key: Pexels API key (or from PEXELS_API_KEY env var)
            google_api_key: Google AI API key (or from GOOGLE_API_KEY env var)
        """
        self.scene_extractor = SceneExtractor(api_key=google_api_key)
        self.pexels_downloader = PexelsDownloader(api_key=pexels_api_key)
    
    def process_text(
        self,
        text: str,
        output_dir: str | Path = './ai_videos',
        num_scenes: int = 10,
        videos_per_scene: int = 1,
        quality: str = 'hd',
        orientation: Optional[str] = None,
        auto_orientation: bool = True
    ) -> dict:
        """
        Process text to extract scenes and download videos
        
        Args:
            text: Input text to analyze
            output_dir: Directory to save videos
            num_scenes: Number of scenes to extract
            videos_per_scene: Number of videos to download per scene
            quality: 'hd' or 'best'
            orientation: Force specific orientation, or None
            auto_orientation: Use Gemini's suggested orientation if orientation is None
            
        Returns:
            Dict with analysis results and downloaded file paths
        """
        print("=" * 70)
        print("🎬 AI-Powered Video Downloader")
        print("=" * 70)
        print(f"\n📝 Analyzing text ({len(text)} characters)...\n")
        
        # Extract scenes with context
        if auto_orientation and not orientation:
            analysis = self.scene_extractor.analyze_text_with_context(text, num_scenes)
            scenes = analysis['scenes']
            suggested_orientation = analysis.get('suggested_orientation')
            
            print(f"🎯 Theme: {analysis.get('theme', 'Unknown')}")
            print(f"🎭 Mood: {analysis.get('mood', 'Unknown')}")
            if suggested_orientation:
                print(f"📐 Suggested orientation: {suggested_orientation}")
                orientation = suggested_orientation
        else:
            scenes = self.scene_extractor.extract_scenes(text, num_scenes, orientation)
            analysis = {'scenes': scenes}
        
        print(f"\n✨ Extracted {len(scenes)} scenes:")
        for i, scene in enumerate(scenes, 1):
            print(f"  {i:2d}. {scene}")
        
        print(f"\n📥 Downloading {videos_per_scene} video(s) per scene...")
        print(f"   Quality: {quality.upper()}")
        if orientation:
            print(f"   Orientation: {orientation}")
        
        # Download videos
        results = self.pexels_downloader.download_videos_for_terms(
            search_terms=scenes,
            output_dir=output_dir,
            videos_per_term=videos_per_scene,
            quality=quality,
            orientation=orientation
        )
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 Download Summary")
        print("=" * 70)
        
        total = sum(len(paths) for paths in results.values())
        successful = sum(1 for paths in results.values() if paths)
        
        print(f"\n  Scenes processed: {len(scenes)}")
        print(f"  Successful downloads: {successful}/{len(scenes)} scenes")
        print(f"  Total videos: {total}")
        print(f"  Output directory: {Path(output_dir).absolute()}")
        
        return {
            'analysis': analysis,
            'downloads': results,
            'total_videos': total,
            'output_dir': str(Path(output_dir).absolute())
        }
    
    def process_file(
        self,
        filepath: str | Path,
        output_dir: str | Path = './ai_videos',
        num_scenes: int = 10,
        videos_per_scene: int = 1,
        quality: str = 'hd',
        orientation: Optional[str] = None,
        auto_orientation: bool = True
    ) -> dict:
        """
        Process a text file to extract scenes and download videos
        
        Args:
            filepath: Path to text file
            output_dir: Directory to save videos
            num_scenes: Number of scenes to extract
            videos_per_scene: Number of videos to download per scene
            quality: 'hd' or 'best'
            orientation: Force specific orientation, or None
            auto_orientation: Use Gemini's suggested orientation
            
        Returns:
            Dict with analysis results and downloaded file paths
        """
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        print(f"📄 Reading file: {filepath}")
        text = filepath.read_text(encoding='utf-8')
        
        return self.process_text(
            text=text,
            output_dir=output_dir,
            num_scenes=num_scenes,
            videos_per_scene=videos_per_scene,
            quality=quality,
            orientation=orientation,
            auto_orientation=auto_orientation
        )


def main():
    """Command-line interface"""
    parser = argparse.ArgumentParser(
        description='AI-Powered Pexels Video Downloader - Extract scenes from text and download videos',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process text directly
  python ai_video_downloader.py --text "A lonely traveler walks through the desert at sunset"
  
  # Process a file (lyrics, story, etc.)
  python ai_video_downloader.py --file song_lyrics.txt
  
  # More videos per scene, best quality
  python ai_video_downloader.py --file story.txt --num-scenes 15 --videos-per-scene 3 --quality best
  
  # Force portrait orientation
  python ai_video_downloader.py --text "Your text here" --orientation portrait
        """
    )
    
    # Input source (mutually exclusive)
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('--text', type=str, help='Text to analyze (lyrics, story, etc.)')
    input_group.add_argument('--file', type=str, help='Path to text file')
    
    # Download options
    parser.add_argument('--output', '-o', type=str, default='./ai_videos',
                       help='Output directory (default: ./ai_videos)')
    parser.add_argument('--num-scenes', '-n', type=int, default=10,
                       help='Number of scenes to extract (default: 10)')
    parser.add_argument('--videos-per-scene', '-v', type=int, default=1,
                       help='Videos to download per scene (default: 1)')
    parser.add_argument('--quality', '-q', choices=['hd', 'best'], default='hd',
                       help='Video quality: hd (~1080p) or best (4K) (default: hd)')
    parser.add_argument('--orientation', choices=['landscape', 'portrait', 'square'],
                       help='Force video orientation (default: auto-detect)')
    parser.add_argument('--no-auto-orientation', action='store_true',
                       help='Disable automatic orientation detection')
    
    # API keys (optional, can use env vars)
    parser.add_argument('--pexels-key', type=str, help='Pexels API key (or use PEXELS_API_KEY env var)')
    parser.add_argument('--google-key', type=str, help='Google AI API key (or use GOOGLE_API_KEY env var)')
    
    args = parser.parse_args()
    
    try:
        # Initialize downloader
        downloader = AIVideoDownloader(
            pexels_api_key=args.pexels_key,
            google_api_key=args.google_key
        )
        
        # Process input
        if args.file:
            results = downloader.process_file(
                filepath=args.file,
                output_dir=args.output,
                num_scenes=args.num_scenes,
                videos_per_scene=args.videos_per_scene,
                quality=args.quality,
                orientation=args.orientation,
                auto_orientation=not args.no_auto_orientation
            )
        else:
            results = downloader.process_text(
                text=args.text,
                output_dir=args.output,
                num_scenes=args.num_scenes,
                videos_per_scene=args.videos_per_scene,
                quality=args.quality,
                orientation=args.orientation,
                auto_orientation=not args.no_auto_orientation
            )
        
        print("\n✅ Done!")
        
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("\nMake sure you have set both API keys:")
        print("  export PEXELS_API_KEY='your-pexels-key'")
        print("  export GOOGLE_API_KEY='your-google-key'")
        return 1
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
