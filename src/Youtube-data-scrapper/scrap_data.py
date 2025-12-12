import os
from typing import List, Optional
import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi
import re
import argparse
import sys


def extract_video_id(url: str) -> str:
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?]*)',
        r'youtube\.com\/embed\/([^&\n?]*)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    
    # If no pattern matches, assume it's already a video ID
    return url


def download_audio(url: str, output_path: str = "./downloads") -> str:
    # Create output directory if it doesn't exist
    os.makedirs(output_path, exist_ok=True)
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': False,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        # Change extension to mp3
        audio_file = os.path.splitext(filename)[0] + '.mp3'
        
    return audio_file


def download_playlist_audio(playlist_url: str, output_path: str = "./downloads") -> List[str]:
    # Create output directory if it doesn't exist
    os.makedirs(output_path, exist_ok=True)
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(output_path, '%(playlist_index)s - %(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': False,
    }
    
    downloaded_files = []
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        playlist_info = ydl.extract_info(playlist_url, download=True)
        
        if 'entries' in playlist_info:
            for entry in playlist_info['entries']:
                if entry:
                    filename = ydl.prepare_filename(entry)
                    audio_file = os.path.splitext(filename)[0] + '.mp3'
                    downloaded_files.append(audio_file)
    
    return downloaded_files


def download_subtitles(url: str, output_path: str = "./downloads", languages: Optional[List[str]] = None) -> str:
    if languages is None:
        languages = ['en']
    
    # Create output directory if it doesn't exist
    os.makedirs(output_path, exist_ok=True)
    
    # Extract video ID from URL
    video_id = extract_video_id(url)
    
    try:
        # Get transcript
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        
        # Try to get transcript in preferred languages
        transcript = None
        for lang in languages:
            try:
                transcript = transcript_list.find_transcript([lang])
                break
            except:
                continue
        
        # If no transcript found in preferred languages, get any available
        if transcript is None:
            transcript = transcript_list.find_generated_transcript(['en'])
        
        # Fetch the transcript
        subtitle_data = transcript.fetch()
        
        # Save to file
        output_file = os.path.join(output_path, f"{video_id}_subtitles.txt")
        with open(output_file, 'w', encoding='utf-8') as f:
            for entry in subtitle_data:
                f.write(f"{entry['text']}\n")
        
        return output_file
        
    except Exception as e:
        raise Exception(f"Failed to download subtitles: {str(e)}")


def download_playlist_subtitles(playlist_url: str, output_path: str = "./downloads", languages: Optional[List[str]] = None) -> List[str]:
    if languages is None:
        languages = ['en']
    
    # Create output directory if it doesn't exist
    os.makedirs(output_path, exist_ok=True)
    
    # Get playlist info
    ydl_opts = {
        'quiet': True,
        'extract_flat': True,
    }
    
    subtitle_files = []
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        playlist_info = ydl.extract_info(playlist_url, download=False)
        
        if 'entries' in playlist_info:
            for entry in playlist_info['entries']:
                if entry:
                    video_url = f"https://www.youtube.com/watch?v={entry['id']}"
                    try:
                        subtitle_file = download_subtitles(video_url, output_path, languages)
                        subtitle_files.append(subtitle_file)
                        print(f"Downloaded subtitles for: {entry.get('title', entry['id'])}")
                    except Exception as e:
                        print(f"Failed to download subtitles for {entry.get('title', entry['id'])}: {str(e)}")
    
    return subtitle_files


def is_playlist(url: str) -> bool:
    """Check if the URL is a playlist URL."""
    return 'playlist' in url.lower() or 'list=' in url


def main():
    parser = argparse.ArgumentParser(
        description='Download audio and/or subtitles from YouTube videos or playlists',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download both audio and subtitles from a single video
  python scrap_data.py https://www.youtube.com/watch?v=dQw4w9WgXcQ --audio --subtitles
  
  # Download only audio from a playlist
  python scrap_data.py "https://www.youtube.com/playlist?list=PLAYLIST_ID" --audio
  
  # Download only subtitles from a video with custom output path
  python scrap_data.py https://www.youtube.com/watch?v=dQw4w9WgXcQ --subtitles --output ./my_downloads
  
  # Download subtitles in multiple languages
  python scrap_data.py https://www.youtube.com/watch?v=dQw4w9WgXcQ --subtitles --languages en es fr
        """
    )
    
    parser.add_argument('url', type=str, help='YouTube video or playlist URL')
    parser.add_argument('--audio', '-a', action='store_true', help='Download audio')
    parser.add_argument('--subtitles', '-s', action='store_true', help='Download subtitles/transcripts')
    parser.add_argument('--output', '-o', type=str, default='./downloads', 
                        help='Output directory path (default: ./downloads)')
    parser.add_argument('--languages', '-l', type=str, nargs='+', default=['en'],
                        help='Languages for subtitles (default: en). Example: --languages en es fr')
    
    args = parser.parse_args()
    
    # If neither audio nor subtitles is specified, download both
    if not args.audio and not args.subtitles:
        args.audio = True
        args.subtitles = True
        print("No download option specified. Downloading both audio and subtitles.\n")
    
    url = args.url
    output_path = args.output
    languages = args.languages
    
    # Detect if it's a playlist or single video
    is_playlist_url = is_playlist(url)
    
    print(f"{'='*60}")
    print(f"YouTube Downloader")
    print(f"{'='*60}")
    print(f"URL: {url}")
    print(f"Type: {'Playlist' if is_playlist_url else 'Single Video'}")
    print(f"Output: {output_path}")
    print(f"Download Audio: {args.audio}")
    print(f"Download Subtitles: {args.subtitles}")
    if args.subtitles:
        print(f"Subtitle Languages: {', '.join(languages)}")
    print(f"{'='*60}\n")
    
    try:
        # Download audio
        if args.audio:
            print("📥 Downloading audio...")
            if is_playlist_url:
                audio_files = download_playlist_audio(url, output_path)
                print(f"✅ Successfully downloaded {len(audio_files)} audio files")
                for i, file in enumerate(audio_files, 1):
                    print(f"  {i}. {file}")
            else:
                audio_file = download_audio(url, output_path)
                print(f"✅ Audio downloaded to: {audio_file}")
            print()
        
        # Download subtitles
        if args.subtitles:
            print("📥 Downloading subtitles...")
            if is_playlist_url:
                subtitle_files = download_playlist_subtitles(url, output_path, languages)
                print(f"✅ Successfully downloaded {len(subtitle_files)} subtitle files")
                for i, file in enumerate(subtitle_files, 1):
                    print(f"  {i}. {file}")
            else:
                subtitle_file = download_subtitles(url, output_path, languages)
                print(f"✅ Subtitles downloaded to: {subtitle_file}")
            print()
        
        print(f"{'='*60}")
        print("✨ All downloads completed successfully!")
        print(f"{'='*60}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

