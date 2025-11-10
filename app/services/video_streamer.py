"""
Video Streamer service - Video streaming platform with adaptive bitrate and interactive elements
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class VideoStreamerService:
    """Service for video streaming"""
    
    def __init__(self):
        self.streams_dir = Path(settings.UPLOAD_DIR) / "video_streamer"
        self.streams_dir.mkdir(parents=True, exist_ok=True)
        self.streams_file = self.streams_dir / "streams.json"
        self.videos_file = self.streams_dir / "videos.json"
        self._streams = self._load_streams()
        self._videos = self._load_videos()
    
    def _load_streams(self) -> Dict[str, Any]:
        """Load streams from file"""
        if self.streams_file.exists():
            try:
                with open(self.streams_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_streams(self):
        """Save streams to file"""
        try:
            with open(self.streams_file, 'w', encoding='utf-8') as f:
                json.dump(self._streams, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving streams: {e}")
    
    def _load_videos(self) -> Dict[str, Any]:
        """Load videos from file"""
        if self.videos_file.exists():
            try:
                with open(self.videos_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_videos(self):
        """Save videos to file"""
        try:
            with open(self.videos_file, 'w', encoding='utf-8') as f:
                json.dump(self._videos, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving videos: {e}")
    
    def create_stream(
        self,
        stream_title: str,
        description: str,
        stream_type: str = "live",
        adaptive_bitrate: bool = True,
        interactive_elements: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Create a video stream
        
        Args:
            stream_title: Stream title
            description: Stream description
            stream_type: Stream type (live, vod)
            adaptive_bitrate: Enable adaptive bitrate
            interactive_elements: Optional interactive elements
        
        Returns:
            Dictionary with stream creation result
        """
        try:
            stream_id = f"stream_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            stream_data = {
                "stream_id": stream_id,
                "stream_title": stream_title,
                "description": description,
                "stream_type": stream_type,
                "adaptive_bitrate": adaptive_bitrate,
                "bitrates": ["240p", "360p", "480p", "720p", "1080p"] if adaptive_bitrate else ["720p"],
                "interactive_elements": interactive_elements or [],
                "status": "created",
                "viewers": 0,
                "created_at": datetime.now().isoformat(),
                "started_at": None,
                "ended_at": None
            }
            
            self._streams[stream_id] = stream_data
            self._save_streams()
            
            return {
                "success": True,
                "message": f"Stream '{stream_title}' created successfully",
                "stream_id": stream_id,
                "stream_url": f"/stream/{stream_id}",
                "stream": stream_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def upload_video(
        self,
        video_title: str,
        description: str,
        file_path: str,
        adaptive_bitrate: bool = True
    ) -> Dict[str, Any]:
        """Upload a video for on-demand streaming"""
        try:
            video_id = f"video_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            video_data = {
                "video_id": video_id,
                "video_title": video_title,
                "description": description,
                "file_path": file_path,
                "adaptive_bitrate": adaptive_bitrate,
                "bitrates": ["240p", "360p", "480p", "720p", "1080p"] if adaptive_bitrate else ["720p"],
                "status": "processing",
                "views": 0,
                "duration": None,
                "created_at": datetime.now().isoformat()
            }
            
            self._videos[video_id] = video_data
            self._save_videos()
            
            return {
                "success": True,
                "message": f"Video '{video_title}' uploaded successfully",
                "video_id": video_id,
                "video_url": f"/video/{video_id}",
                "video": video_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def start_stream(self, stream_id: str) -> Dict[str, Any]:
        """Start a live stream"""
        try:
            stream = self._streams.get(stream_id)
            if not stream:
                return {
                    "success": False,
                    "error": f"Stream '{stream_id}' not found"
                }
            
            stream["status"] = "live"
            stream["started_at"] = datetime.now().isoformat()
            self._save_streams()
            
            return {
                "success": True,
                "message": "Stream started",
                "stream": stream
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def stop_stream(self, stream_id: str) -> Dict[str, Any]:
        """Stop a live stream"""
        try:
            stream = self._streams.get(stream_id)
            if not stream:
                return {
                    "success": False,
                    "error": f"Stream '{stream_id}' not found"
                }
            
            stream["status"] = "ended"
            stream["ended_at"] = datetime.now().isoformat()
            self._save_streams()
            
            return {
                "success": True,
                "message": "Stream stopped",
                "stream": stream
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_stream(self, stream_id: str) -> Optional[Dict[str, Any]]:
        """Get stream information"""
        return self._streams.get(stream_id)
    
    def list_streams(self, stream_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """List streams with optional filter"""
        streams = list(self._streams.values())
        
        if stream_type:
            streams = [s for s in streams if s.get("stream_type") == stream_type]
        
        return [
            {
                "stream_id": stream["stream_id"],
                "stream_title": stream.get("stream_title", ""),
                "stream_type": stream.get("stream_type", ""),
                "status": stream.get("status", ""),
                "viewers": stream.get("viewers", 0),
                "created_at": stream.get("created_at", "")
            }
            for stream in streams
        ]
    
    def list_videos(self) -> List[Dict[str, Any]]:
        """List all videos"""
        return [
            {
                "video_id": video["video_id"],
                "video_title": video.get("video_title", ""),
                "status": video.get("status", ""),
                "views": video.get("views", 0),
                "created_at": video.get("created_at", "")
            }
            for video in self._videos.values()
        ]

