#!/usr/bin/env python3
"""
Example usage of AI Video Downloader
Shows different ways to use the tool programmatically
"""

from ai_video_downloader import AIVideoDownloader

# Initialize (will use environment variables for API keys)
downloader = AIVideoDownloader()

# Example 1: Simple text processing
print("\n" + "="*70)
print("EXAMPLE 1: Short narrative")
print("="*70)

story = """
The old lighthouse stood silent against the storm. 
Waves crashed against rocky cliffs as lightning split the dark sky.
Inside, a lone keeper watched the sea through rain-streaked windows,
remembering the ships he'd guided home over decades of service.
"""

results1 = downloader.process_text(
    text=story,
    num_scenes=5,
    videos_per_scene=1,
    quality='hd'
)

# Example 2: Song lyrics
print("\n" + "="*70)
print("EXAMPLE 2: Song lyrics")
print("="*70)

lyrics = """
Walking down these empty streets at midnight
City lights reflecting in the rain
Every corner holds a memory
Of a love that slipped away like summer days

The coffee shop where we first met
Your laugh still echoes in my mind
Now I'm just another silhouette
Trying to leave the past behind
"""

results2 = downloader.process_text(
    text=lyrics,
    output_dir='./music_video',
    num_scenes=8,
    videos_per_scene=2,  # Get 2 variations per scene
    quality='hd',
    auto_orientation=True  # Let AI decide orientation
)

# Example 3: Process from file
print("\n" + "="*70)
print("EXAMPLE 3: File processing")
print("="*70)

# Assuming you have a text file
try:
    results3 = downloader.process_file(
        filepath='./sample_text.txt',
        output_dir='./file_videos',
        num_scenes=10,
        videos_per_scene=1,
        quality='hd',
        orientation='landscape'  # Force landscape
    )
except FileNotFoundError:
    print("⚠️  sample_text.txt not found, skipping this example")

# Example 4: Movie scene description
print("\n" + "="*70)
print("EXAMPLE 4: Movie scene")
print("="*70)

scene = """
INT. DYSTOPIAN APARTMENT - NIGHT

Rain hammers against grimy windows. Neon signs flicker outside,
casting red and blue shadows across sparse furniture. A figure
sits hunched over a glowing computer screen, fingers flying across
the keyboard. Emergency sirens wail in the distance. On the wall,
a broken clock reads 3:47 AM.
"""

results4 = downloader.process_text(
    text=scene,
    output_dir='./movie_scenes',
    num_scenes=6,
    videos_per_scene=1,
    quality='best',  # 4K quality
    orientation='landscape'
)

# Access results
print("\n" + "="*70)
print("RESULTS STRUCTURE")
print("="*70)
print(f"\nScenes extracted: {results1['analysis']['scenes']}")
print(f"Total videos downloaded: {results1['total_videos']}")
print(f"Output directory: {results1['output_dir']}")

# Iterate through downloads
for scene, video_paths in results1['downloads'].items():
    if video_paths:
        print(f"\n'{scene}': {len(video_paths)} video(s)")
        for path in video_paths:
            print(f"  - {path}")
