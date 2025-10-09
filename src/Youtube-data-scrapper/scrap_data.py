import os
from typing import List, Optional
import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi
import re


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


# Example usage
if __name__ == "__main__":
    # Example: Download audio from a single video
    # video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    # audio_file = download_audio(video_url)
    # print(f"Audio downloaded to: {audio_file}")
    
    # Example: Download subtitles from a single video
    # subtitles_file = download_subtitles(video_url)
    # print(f"Subtitles downloaded to: {subtitles_file}")
    
    # Example: Download audio from a playlist
    # playlist_url = "https://www.youtube.com/playlist?list=YOUR_PLAYLIST_ID"
    # audio_files = download_playlist_audio(playlist_url)
    # print(f"Downloaded {len(audio_files)} audio files")
    
    # Example: Download subtitles from a playlist
    # subtitle_files = download_playlist_subtitles(playlist_url)
    # print(f"Downloaded {len(subtitle_files)} subtitle files")
    
    pass

