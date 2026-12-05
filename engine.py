"""
HERLES 3.0 — Download Engine
Motor de descarga unificado para YouTube, Instagram, X, TikTok.
Usa yt-dlp con cookies de Firefox para evitar bloqueos de bot.
"""

import os
import re
import yt_dlp

# ──────────────────────────────────────────────────────────────
# CONSTANTES
# ──────────────────────────────────────────────────────────────

DOWNLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")

PLATFORMS = {
    "youtube.com":    "YouTube",
    "youtu.be":       "YouTube",
    "instagram.com":  "Instagram",
    "x.com":          "X",
    "twitter.com":    "X",
    "tiktok.com":     "TikTok",
}


# ──────────────────────────────────────────────────────────────
# DETECCIÓN
# ──────────────────────────────────────────────────────────────

def detect_platform(url: str) -> str:
    url_lower = url.lower()
    for domain, platform in PLATFORMS.items():
        if domain in url_lower:
            return platform
    return "Desconocida"


def is_playlist(url: str) -> bool:
    """Detecta si una URL de YouTube es una playlist."""
    return bool(re.search(r"[?&]list=", url))


# ──────────────────────────────────────────────────────────────
# HELPERS
# ──────────────────────────────────────────────────────────────

def create_folder(platform: str, media_type: str) -> str:
    folder = os.path.join(DOWNLOAD_DIR, platform, media_type)
    os.makedirs(folder, exist_ok=True)
    return folder


def format_size(num_bytes) -> str:
    if not num_bytes:
        return "N/A"
    for unit in ["B", "KB", "MB", "GB"]:
        if num_bytes < 1024:
            return f"{num_bytes:.0f} {unit}" if unit == "B" else f"{num_bytes:.1f} {unit}"
        num_bytes /= 1024
    return f"{num_bytes:.1f} TB"


def label_for_height(height: int) -> str:
    labels = {
        2160: "2160p (4K)",
        1440: "1440p (2K)",
        1080: "1080p (Full HD)",
        720:  "720p (HD)",
        480:  "480p (SD)",
        360:  "360p",
        240:  "240p",
        144:  "144p",
    }
    return labels.get(height, f"{height}p")


# ──────────────────────────────────────────────────────────────
# BASE YT-DLP OPTIONS  (cookies de Firefox para evitar bot)
# ──────────────────────────────────────────────────────────────

def _base_opts() -> dict:
    """Opciones base que siempre incluyen cookies de Firefox."""
    return {
        "cookiesfrombrowser": ("firefox",),
    }


# ──────────────────────────────────────────────────────────────
# CONSULTAR FORMATOS
# ──────────────────────────────────────────────────────────────

def fetch_formats(url: str) -> dict:
    """Obtiene los formatos disponibles. Usa process=False y luego fallback con allow_unplayable_formats."""
    opts = {
        **_base_opts(),
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "allow_unplayable_formats": True,
    }
    # process=False trae los formatos raw sin validar el selector
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False, process=False)
    return info


def fetch_playlist_info(url: str) -> dict:
    """Extrae info de una playlist completa (sin descargar)."""
    opts = {
        **_base_opts(),
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,
        "skip_download": True,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    return info


# ──────────────────────────────────────────────────────────────
# CONSTRUIR OPCIONES DE FORMATO
# ──────────────────────────────────────────────────────────────

def build_video_options(info: dict) -> list[dict]:
    formats = info.get("formats") or []
    by_height: dict[int, dict] = {}

    for fmt in formats:
        height = fmt.get("height")
        vcodec = fmt.get("vcodec")
        if not height or vcodec in (None, "none"):
            continue

        current = by_height.get(height)
        # Preferir formatos que ya tengan audio (evita problemas de merge)
        has_audio = fmt.get("acodec") not in (None, "none")
        current_has_audio = current.get("acodec") not in (None, "none") if current else False

        score = fmt.get("tbr") or 0
        current_score = current.get("tbr") or 0 if current else 0

        if current is None:
            by_height[height] = fmt
        elif has_audio and not current_has_audio:
            # Preferir formato con audio integrado
            by_height[height] = fmt
        elif has_audio == current_has_audio and score > current_score:
            by_height[height] = fmt

    return sorted(by_height.values(), key=lambda f: f.get("height", 0), reverse=True)


def build_audio_options(info: dict) -> list[dict]:
    formats = info.get("formats") or []
    audio_only = [
        f for f in formats
        if f.get("vcodec") in (None, "none") and f.get("acodec") not in (None, "none")
    ]
    audio_only.sort(key=lambda f: f.get("abr") or 0, reverse=True)
    return audio_only


# ──────────────────────────────────────────────────────────────
# PROGRESS HOOK  (para la GUI)
# ──────────────────────────────────────────────────────────────

class DownloadProgress:
    """Wrapper para reportar progreso a la GUI."""

    def __init__(self, callback=None):
        self.callback = callback  # callback(percent, speed, eta, status)

    def hook(self, d):
        if not self.callback:
            return

        status = d.get("status", "")

        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            speed = d.get("speed") or 0
            eta = d.get("eta") or 0

            percent = (downloaded / total * 100) if total > 0 else 0
            speed_str = format_size(speed) + "/s" if speed else "..."
            eta_str = f"{eta}s" if eta else "..."

            self.callback(percent, speed_str, eta_str, "downloading")

        elif status == "finished":
            self.callback(100, "", "", "finished")

        elif status == "error":
            self.callback(0, "", "", "error")


# ──────────────────────────────────────────────────────────────
# DESCARGAR VIDEO / AUDIO
# ──────────────────────────────────────────────────────────────

def download_single(url: str, media_type: str, format_id: str = None,
                    progress_callback=None) -> tuple[bool, str]:
    """
    Descarga un solo video/audio.
    Returns: (success: bool, message: str)
    """
    platform = detect_platform(url)
    if platform == "Desconocida":
        return False, "Plataforma no reconocida"

    folder = create_folder(platform, media_type)
    progress = DownloadProgress(progress_callback)

    if media_type == "audio":
        fmt_selector = format_id if format_id else "bestaudio/best"
        opts = {
            **_base_opts(),
            "format": fmt_selector,
            "outtmpl": os.path.join(folder, "%(title)s.%(ext)s"),
            "noplaylist": True,
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
            "progress_hooks": [progress.hook],
            "quiet": True,
            "no_warnings": True,
            "restrictfilenames": True,
        }
    else:
        # Fallback progresivo: merge → solo video con audio → best genérico
        if format_id:
            fmt_selector = f"{format_id}+bestaudio/{format_id}/bestvideo*+bestaudio/best"
        else:
            fmt_selector = "bestvideo*+bestaudio/best"
        opts = {
            **_base_opts(),
            "format": fmt_selector,
            "merge_output_format": "mp4",
            "outtmpl": os.path.join(folder, "%(title)s.%(ext)s"),
            "noplaylist": True,
            "progress_hooks": [progress.hook],
            "quiet": True,
            "no_warnings": True,
            "restrictfilenames": True,
        }

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        return True, f"Descargado en: {folder}"
    except Exception as e:
        return False, str(e)


def download_playlist(url: str, media_type: str, quality: str = "best",
                      progress_callback=None) -> tuple[bool, str]:
    """
    Descarga una playlist completa de YouTube.
    quality: 'best', '1080', '720', '480', etc.
    """
    platform = "YouTube"
    folder = create_folder(platform, media_type)
    progress = DownloadProgress(progress_callback)

    if media_type == "audio":
        opts = {
            **_base_opts(),
            "format": "bestaudio/best",
            "outtmpl": os.path.join(folder, "%(playlist_title)s", "%(playlist_index)03d - %(title)s.%(ext)s"),
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
            "progress_hooks": [progress.hook],
            "quiet": True,
            "no_warnings": True,
            "restrictfilenames": True,
            "ignoreerrors": True,
        }
    else:
        if quality == "best":
            fmt_selector = "bestvideo+bestaudio/best"
        else:
            fmt_selector = f"bestvideo[height<={quality}]+bestaudio/best[height<={quality}]/best"

        opts = {
            **_base_opts(),
            "format": fmt_selector,
            "merge_output_format": "mp4",
            "outtmpl": os.path.join(folder, "%(playlist_title)s", "%(playlist_index)03d - %(title)s.%(ext)s"),
            "progress_hooks": [progress.hook],
            "quiet": True,
            "no_warnings": True,
            "restrictfilenames": True,
            "ignoreerrors": True,
        }

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        return True, f"Playlist descargada en: {folder}"
    except Exception as e:
        return False, str(e)


# ──────────────────────────────────────────────────────────────
# ESTADÍSTICAS DE DESCARGAS
# ──────────────────────────────────────────────────────────────

def get_download_stats() -> dict:
    """Retorna conteo de archivos por plataforma y tipo."""
    stats = {}
    for platform in ["YouTube", "Instagram", "X", "TikTok", "Spotify"]:
        video_folder = os.path.join(DOWNLOAD_DIR, platform, "video")
        audio_folder = os.path.join(DOWNLOAD_DIR, platform, "audio")
        stats[platform] = {
            "video": len(os.listdir(video_folder)) if os.path.exists(video_folder) else 0,
            "audio": len(os.listdir(audio_folder)) if os.path.exists(audio_folder) else 0,
        }
    return stats


def get_downloaded_files(platform: str = None) -> list[dict]:
    """Lista archivos descargados con metadatos."""
    files = []
    platforms = [platform] if platform else ["YouTube", "Instagram", "X", "TikTok", "Spotify"]

    for plat in platforms:
        for media_type in ["video", "audio"]:
            folder = os.path.join(DOWNLOAD_DIR, plat, media_type)
            if not os.path.exists(folder):
                continue
            for root, dirs, filenames in os.walk(folder):
                for filename in filenames:
                    filepath = os.path.join(root, filename)
                    size = os.path.getsize(filepath)
                    files.append({
                        "name": filename,
                        "path": filepath,
                        "platform": plat,
                        "type": media_type,
                        "size": size,
                        "size_str": format_size(size),
                    })
    return files
