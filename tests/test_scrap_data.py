import pytest
import os
from unittest.mock import Mock, patch, MagicMock, mock_open
import sys

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'Youtube-data-scrapper'))

import scrap_data
from scrap_data import (
    extract_video_id,
    download_audio,
    download_subtitles,
    download_playlist_audio,
    download_playlist_subtitles
)


class TestExtractVideoId:
    """Tests for the extract_video_id function"""
    
    def test_extract_from_watch_url(self):
        """Test extraction from standard watch URL"""
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        assert extract_video_id(url) == "dQw4w9WgXcQ"
    
    def test_extract_from_watch_url_with_params(self):
        """Test extraction from watch URL with additional parameters"""
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=30s"
        assert extract_video_id(url) == "dQw4w9WgXcQ"
    
    def test_extract_from_short_url(self):
        """Test extraction from youtu.be short URL"""
        url = "https://youtu.be/dQw4w9WgXcQ"
        assert extract_video_id(url) == "dQw4w9WgXcQ"
    
    def test_extract_from_short_url_with_params(self):
        """Test extraction from short URL with parameters"""
        url = "https://youtu.be/dQw4w9WgXcQ?t=30"
        assert extract_video_id(url) == "dQw4w9WgXcQ"
    
    def test_extract_from_embed_url(self):
        """Test extraction from embed URL"""
        url = "https://www.youtube.com/embed/dQw4w9WgXcQ"
        assert extract_video_id(url) == "dQw4w9WgXcQ"
    
    def test_extract_from_plain_id(self):
        """Test when input is already a video ID"""
        video_id = "dQw4w9WgXcQ"
        assert extract_video_id(video_id) == "dQw4w9WgXcQ"
    
    def test_extract_from_mobile_url(self):
        """Test extraction from mobile YouTube URL"""
        url = "https://m.youtube.com/watch?v=dQw4w9WgXcQ"
        assert extract_video_id(url) == "dQw4w9WgXcQ"


class TestDownloadAudio:
    """Tests for the download_audio function"""
    
    @patch('scrap_data.yt_dlp.YoutubeDL')
    @patch('scrap_data.os.makedirs')
    def test_download_audio_success(self, mock_makedirs, mock_ytdl):
        """Test successful audio download"""
        # Setup mock
        mock_ydl_instance = MagicMock()
        mock_ytdl.return_value.__enter__.return_value = mock_ydl_instance
        
        mock_info = {'title': 'Test Video', 'ext': 'webm'}
        mock_ydl_instance.extract_info.return_value = mock_info
        mock_ydl_instance.prepare_filename.return_value = './downloads/Test Video.webm'
        
        # Call function
        result = download_audio("https://www.youtube.com/watch?v=test123")
        
        # Assertions
        mock_makedirs.assert_called_once_with("./downloads", exist_ok=True)
        mock_ydl_instance.extract_info.assert_called_once()
        assert result == './downloads/Test Video.mp3'
    
    @patch('scrap_data.yt_dlp.YoutubeDL')
    @patch('scrap_data.os.makedirs')
    def test_download_audio_custom_path(self, mock_makedirs, mock_ytdl):
        """Test audio download with custom output path"""
        # Setup mock
        mock_ydl_instance = MagicMock()
        mock_ytdl.return_value.__enter__.return_value = mock_ydl_instance
        
        mock_info = {'title': 'Test Video', 'ext': 'webm'}
        mock_ydl_instance.extract_info.return_value = mock_info
        mock_ydl_instance.prepare_filename.return_value = '/custom/path/Test Video.webm'
        
        # Call function
        result = download_audio("https://www.youtube.com/watch?v=test123", output_path="/custom/path")
        
        # Assertions
        mock_makedirs.assert_called_once_with("/custom/path", exist_ok=True)
        assert result == '/custom/path/Test Video.mp3'


class TestDownloadPlaylistAudio:
    """Tests for the download_playlist_audio function"""
    
    @patch('scrap_data.yt_dlp.YoutubeDL')
    @patch('scrap_data.os.makedirs')
    def test_download_playlist_audio_success(self, mock_makedirs, mock_ytdl):
        """Test successful playlist audio download"""
        # Setup mock
        mock_ydl_instance = MagicMock()
        mock_ytdl.return_value.__enter__.return_value = mock_ydl_instance
        
        mock_entries = [
            {'title': 'Video 1', 'ext': 'webm'},
            {'title': 'Video 2', 'ext': 'webm'},
            {'title': 'Video 3', 'ext': 'webm'}
        ]
        mock_playlist_info = {'entries': mock_entries}
        mock_ydl_instance.extract_info.return_value = mock_playlist_info
        
        # Mock prepare_filename to return different names
        mock_ydl_instance.prepare_filename.side_effect = [
            './downloads/1 - Video 1.webm',
            './downloads/2 - Video 2.webm',
            './downloads/3 - Video 3.webm'
        ]
        
        # Call function
        result = download_playlist_audio("https://www.youtube.com/playlist?list=test")
        
        # Assertions
        mock_makedirs.assert_called_once_with("./downloads", exist_ok=True)
        assert len(result) == 3
        assert result[0] == './downloads/1 - Video 1.mp3'
        assert result[1] == './downloads/2 - Video 2.mp3'
        assert result[2] == './downloads/3 - Video 3.mp3'
    
    @patch('scrap_data.yt_dlp.YoutubeDL')
    @patch('scrap_data.os.makedirs')
    def test_download_playlist_audio_with_none_entries(self, mock_makedirs, mock_ytdl):
        """Test playlist download with some None entries (deleted videos)"""
        # Setup mock
        mock_ydl_instance = MagicMock()
        mock_ytdl.return_value.__enter__.return_value = mock_ydl_instance
        
        mock_entries = [
            {'title': 'Video 1', 'ext': 'webm'},
            None,  # Deleted or unavailable video
            {'title': 'Video 2', 'ext': 'webm'}
        ]
        mock_playlist_info = {'entries': mock_entries}
        mock_ydl_instance.extract_info.return_value = mock_playlist_info
        mock_ydl_instance.prepare_filename.side_effect = [
            './downloads/1 - Video 1.webm',
            './downloads/3 - Video 2.webm'
        ]
        
        # Call function
        result = download_playlist_audio("https://www.youtube.com/playlist?list=test")
        
        # Assertions
        assert len(result) == 2


class TestDownloadSubtitles:
    """Tests for the download_subtitles function"""
    
    @patch('scrap_data.YouTubeTranscriptApi')
    @patch('scrap_data.os.makedirs')
    @patch('builtins.open', new_callable=mock_open)
    def test_download_subtitles_success(self, mock_file, mock_makedirs, mock_transcript_api):
        """Test successful subtitle download"""
        # Setup mock
        mock_transcript = MagicMock()
        mock_transcript.fetch.return_value = [
            {'text': 'Hello world', 'start': 0.0, 'duration': 2.0},
            {'text': 'This is a test', 'start': 2.0, 'duration': 2.0}
        ]
        
        mock_transcript_list = MagicMock()
        mock_transcript_list.find_transcript.return_value = mock_transcript
        mock_transcript_api.list_transcripts.return_value = mock_transcript_list
        
        # Call function
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        result = download_subtitles(url)
        
        # Assertions
        mock_makedirs.assert_called_once_with("./downloads", exist_ok=True)
        mock_transcript_api.list_transcripts.assert_called_once_with("dQw4w9WgXcQ")
        assert result == './downloads/dQw4w9WgXcQ_subtitles.txt'
        
        # Check file write calls
        handle = mock_file()
        assert handle.write.call_count == 2
        handle.write.assert_any_call('Hello world\n')
        handle.write.assert_any_call('This is a test\n')
    
    @patch('scrap_data.YouTubeTranscriptApi')
    @patch('scrap_data.os.makedirs')
    @patch('builtins.open', new_callable=mock_open)
    def test_download_subtitles_custom_language(self, mock_file, mock_makedirs, mock_transcript_api):
        """Test subtitle download with custom language"""
        # Setup mock
        mock_transcript = MagicMock()
        mock_transcript.fetch.return_value = [
            {'text': 'Hola mundo', 'start': 0.0, 'duration': 2.0}
        ]
        
        mock_transcript_list = MagicMock()
        mock_transcript_list.find_transcript.return_value = mock_transcript
        mock_transcript_api.list_transcripts.return_value = mock_transcript_list
        
        # Call function
        url = "https://www.youtube.com/watch?v=test123"
        result = download_subtitles(url, languages=['es'])
        
        # Assertions
        mock_transcript_list.find_transcript.assert_called_once_with(['es'])
        assert result == './downloads/test123_subtitles.txt'
    
    @patch('scrap_data.YouTubeTranscriptApi')
    @patch('scrap_data.os.makedirs')
    def test_download_subtitles_failure(self, mock_makedirs, mock_transcript_api):
        """Test subtitle download failure"""
        # Setup mock to raise exception
        mock_transcript_api.list_transcripts.side_effect = Exception("No transcripts available")
        
        # Call function and expect exception
        url = "https://www.youtube.com/watch?v=test123"
        with pytest.raises(Exception) as exc_info:
            download_subtitles(url)
        
        assert "Failed to download subtitles" in str(exc_info.value)


class TestDownloadPlaylistSubtitles:
    """Tests for the download_playlist_subtitles function"""
    
    @patch('scrap_data.download_subtitles')
    @patch('scrap_data.yt_dlp.YoutubeDL')
    @patch('scrap_data.os.makedirs')
    def test_download_playlist_subtitles_success(self, mock_makedirs, mock_ytdl, mock_download_subs):
        """Test successful playlist subtitles download"""
        # Setup mock
        mock_ydl_instance = MagicMock()
        mock_ytdl.return_value.__enter__.return_value = mock_ydl_instance
        
        mock_entries = [
            {'id': 'video1', 'title': 'Video 1'},
            {'id': 'video2', 'title': 'Video 2'},
            {'id': 'video3', 'title': 'Video 3'}
        ]
        mock_playlist_info = {'entries': mock_entries}
        mock_ydl_instance.extract_info.return_value = mock_playlist_info
        
        # Mock download_subtitles to return file paths
        mock_download_subs.side_effect = [
            './downloads/video1_subtitles.txt',
            './downloads/video2_subtitles.txt',
            './downloads/video3_subtitles.txt'
        ]
        
        # Call function
        result = download_playlist_subtitles("https://www.youtube.com/playlist?list=test")
        
        # Assertions
        mock_makedirs.assert_called_once_with("./downloads", exist_ok=True)
        assert len(result) == 3
        assert mock_download_subs.call_count == 3
        assert result[0] == './downloads/video1_subtitles.txt'
        assert result[1] == './downloads/video2_subtitles.txt'
        assert result[2] == './downloads/video3_subtitles.txt'
    
    @patch('scrap_data.download_subtitles')
    @patch('scrap_data.yt_dlp.YoutubeDL')
    @patch('scrap_data.os.makedirs')
    def test_download_playlist_subtitles_partial_failure(self, mock_makedirs, mock_ytdl, mock_download_subs):
        """Test playlist subtitles download with some failures"""
        # Setup mock
        mock_ydl_instance = MagicMock()
        mock_ytdl.return_value.__enter__.return_value = mock_ydl_instance
        
        mock_entries = [
            {'id': 'video1', 'title': 'Video 1'},
            {'id': 'video2', 'title': 'Video 2'},
            {'id': 'video3', 'title': 'Video 3'}
        ]
        mock_playlist_info = {'entries': mock_entries}
        mock_ydl_instance.extract_info.return_value = mock_playlist_info
        
        # Mock download_subtitles to succeed, fail, succeed
        mock_download_subs.side_effect = [
            './downloads/video1_subtitles.txt',
            Exception("No subtitles available"),
            './downloads/video3_subtitles.txt'
        ]
        
        # Call function
        result = download_playlist_subtitles("https://www.youtube.com/playlist?list=test")
        
        # Assertions
        assert len(result) == 2  # Only successful downloads
        assert result[0] == './downloads/video1_subtitles.txt'
        assert result[1] == './downloads/video3_subtitles.txt'
    
    @patch('scrap_data.download_subtitles')
    @patch('scrap_data.yt_dlp.YoutubeDL')
    @patch('scrap_data.os.makedirs')
    def test_download_playlist_subtitles_with_none_entries(self, mock_makedirs, mock_ytdl, mock_download_subs):
        """Test playlist subtitles download with None entries"""
        # Setup mock
        mock_ydl_instance = MagicMock()
        mock_ytdl.return_value.__enter__.return_value = mock_ydl_instance
        
        mock_entries = [
            {'id': 'video1', 'title': 'Video 1'},
            None,  # Deleted or unavailable video
            {'id': 'video2', 'title': 'Video 2'}
        ]
        mock_playlist_info = {'entries': mock_entries}
        mock_ydl_instance.extract_info.return_value = mock_playlist_info
        
        mock_download_subs.side_effect = [
            './downloads/video1_subtitles.txt',
            './downloads/video2_subtitles.txt'
        ]
        
        # Call function
        result = download_playlist_subtitles("https://www.youtube.com/playlist?list=test")
        
        # Assertions
        assert len(result) == 2
        assert mock_download_subs.call_count == 2  # None entry should be skipped

