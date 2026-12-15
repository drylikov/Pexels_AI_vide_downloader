
































































































































































































# AI-Powered Pexels Video Downloader 🎬

Automatically extract visual scenes from text (lyrics, stories, scripts) using Google Gemini AI, then download matching stock videos from Pexels.

## Features

- 🤖 **AI Scene Extraction**: Uses Google Gemini to analyze text and identify compelling visual scenes
- 🎥 **Smart Video Search**: Generates optimized search phrases for Pexels stock footage
- 📐 **Auto-Orientation**: AI suggests optimal video orientation (landscape/portrait/square)
- 🎯 **Context-Aware**: Analyzes theme, mood, and atmosphere to find matching footage
- 📦 **Batch Processing**: Download multiple videos per scene with a single command
- 🎨 **Flexible Input**: Process text directly or from files (lyrics, stories, scripts, etc.)

## Setup

### 1. Install Dependencies

```bash
pip install requests google-generativeai --break-system-packages
```

### 2. Get API Keys

**Pexels API Key** (Free):
1. Visit https://www.pexels.com/api/
2. Sign up and generate an API key

**Google AI Studio API Key** (Free):
1. Visit https://aistudio.google.com/app/apikey
2. Create a new API key

### 3. Set Environment Variables

```bash
# Add to your ~/.bashrc or ~/.zshrc
export PEXELS_API_KEY='your-pexels-api-key-here'
export GOOGLE_API_KEY='your-google-ai-studio-key-here'
```

Or set them temporarily:
```bash
export PEXELS_API_KEY='your-key'
export GOOGLE_API_KEY='your-key'
```

## Usage

### Command Line

**Basic usage with text:**
```bash
python ai_video_downloader.py --text "A lonely traveler walks through the desert at sunset"
```

**Process a file:**
```bash
python ai_video_downloader.py --file sample_lyrics.txt
```

**Advanced options:**
```bash
python ai_video_downloader.py \
  --file story.txt \
  --num-scenes 15 \
  --videos-per-scene 3 \
  --quality best \
  --orientation landscape \
  --output ./my_videos
```

### Command Line Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--text` | | Text to analyze (direct input) | Required* |
| `--file` | | Path to text file | Required* |
| `--output` | `-o` | Output directory | `./ai_videos` |
| `--num-scenes` | `-n` | Number of scenes to extract | `10` |
| `--videos-per-scene` | `-v` | Videos per scene | `1` |
| `--quality` | `-q` | Video quality (`hd` or `best`) | `hd` |
| `--orientation` | | Force orientation (`landscape`, `portrait`, `square`) | Auto-detect |
| `--no-auto-orientation` | | Disable auto-orientation | Enabled |
| `--pexels-key` | | Pexels API key (override env var) | `$PEXELS_API_KEY` |
| `--google-key` | | Google API key (override env var) | `$GOOGLE_API_KEY` |

*Either `--text` or `--file` is required

### Python API

```python
from ai_video_downloader import AIVideoDownloader

# Initialize
downloader = AIVideoDownloader()

# Process text
results = downloader.process_text(
    text="Your story or lyrics here",
    output_dir='./videos',
    num_scenes=10,
    videos_per_scene=2,
    quality='hd',
    auto_orientation=True
)

# Process file
results = downloader.process_file(
    filepath='lyrics.txt',
    output_dir='./music_video',
    num_scenes=8,
    videos_per_scene=1,
    quality='best',
    orientation='landscape'
)

# Access results
print(f"Scenes: {results['analysis']['scenes']}")
print(f"Total videos: {results['total_videos']}")
print(f"Downloads: {results['downloads']}")
```

## Examples

### Example 1: Song Lyrics → Music Video Footage

```bash
# Create a lyrics file
cat > my_song.txt << 'EOF'
Walking down these empty streets at midnight
City lights reflecting in the rain
Every corner holds a memory
Of a love that slipped away
EOF

# Download footage
python ai_video_downloader.py \
  --file my_song.txt \
  --num-scenes 6 \
  --videos-per-scene 2 \
  --quality hd
```

**Output**: 6 scenes with 2 video variations each (12 total videos)

### Example 2: Story Scene → Video Clips

```bash
python ai_video_downloader.py \
  --text "The lighthouse stood against the storm. Waves crashed as lightning split the sky." \
  --num-scenes 4 \
  --quality best \
  --orientation landscape
```

**Output**: 4 high-quality landscape videos

### Example 3: Movie Script → Scene References

```python
from ai_video_downloader import AIVideoDownloader

script = """
INT. CYBERPUNK APARTMENT - NIGHT
Rain hammers against neon-lit windows.
A hacker types furiously on glowing keyboards.
Sirens wail in the distance.
"""

downloader = AIVideoDownloader()
results = downloader.process_text(
    text=script,
    num_scenes=5,
    videos_per_scene=3,
    quality='best'
)
```

## How It Works

1. **AI Analysis**: Gemini analyzes your text to understand:
   - Theme and mood
   - Visual elements and settings
   - Action sequences
   - Recommended video orientation

2. **Scene Extraction**: Creates short, visual search phrases like:
   - ✅ "rain on window night"
   - ✅ "person walking alone"
   - ✅ "desert sunset road"

3. **Video Download**: Searches Pexels and downloads:
   - Best matching videos for each scene
   - Appropriate quality (HD or 4K)
   - Correct orientation

4. **Organized Output**: Saves videos with descriptive filenames:
   ```
   ai_videos/
   ├── rain_on_window_night_1.mp4
   ├── rain_on_window_night_2.mp4
   ├── person_walking_alone_1.mp4
   └── desert_sunset_road_1.mp4
   ```

## Tips for Best Results

### Input Text Tips
- **Be descriptive**: More detail = better scene extraction
- **Include visuals**: Focus on what can be filmed, not just emotions
- **Vary scenes**: Different settings/actions produce better variety

### Search Quality
- **HD quality** (`--quality hd`): Good for most uses, ~1080p, smaller files
- **Best quality** (`--quality best`): 4K when available, larger files

### Orientation
- **Auto-detect** (default): Let AI choose based on content
- **Landscape**: Wide shots, nature, cityscapes (16:9)
- **Portrait**: Phone/social media, close-ups (9:16)
- **Square**: Instagram posts (1:1)

### Number of Scenes
- **Short content** (lyrics, poems): 5-8 scenes
- **Medium content** (stories): 10-15 scenes
- **Long content** (scripts): 15-20+ scenes

## File Structure

```
ai_video_downloader.py    # Main AI-powered downloader
pexels_downloader.py      # Base Pexels API wrapper
example_usage.py          # Example scripts
sample_lyrics.txt         # Sample input file
README.md                 # This file
```

## API Rate Limits

- **Pexels**: 200 requests/hour (free tier)
- **Google AI**: Generous free tier limits

The tool includes automatic delays between requests to stay within limits.

## Troubleshooting

**Error: "API key required"**
- Make sure environment variables are set
- Check: `echo $PEXELS_API_KEY` and `echo $GOOGLE_API_KEY`

**Error: "No videos found"**
- Some search phrases may not return results
- Try increasing `--videos-per-scene` for backup options
- The tool will skip failed scenes and continue

**Videos are low quality**
- Use `--quality best` for 4K downloads
- Some Pexels videos may not have HD versions available

**Wrong orientation**
- Force specific orientation with `--orientation landscape`
- Disable auto-detection with `--no-auto-orientation`

## License

This tool uses:
- **Pexels API**: https://www.pexels.com/api/terms/
- **Google Gemini API**: https://ai.google.dev/terms

All downloaded videos follow Pexels License: Free to use for commercial and non-commercial purposes with attribution appreciated but not required.

## Credits

Built with:
- [Pexels API](https://www.pexels.com/api/) - Stock video library
- [Google Gemini](https://ai.google.dev/) - AI scene extraction
- Python requests, google-generativeai libraries
