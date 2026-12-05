"""
HERLES 3.0 — Spotify Engine
Descarga canciones/playlists/álbumes de Spotify usando spotdl.
"""

import os
import subprocess
import shutil
import json


DOWNLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads", "Spotify")


def is_spotdl_installed() -> bool:
    """Verifica si spotdl está instalado."""
    return shutil.which("spotdl") is not None


def install_spotdl() -> tuple[bool, str]:
    """Intenta instalar spotdl con pip."""
    try:
        result = subprocess.run(
            ["pip", "install", "spotdl"],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            return True, "spotdl instalado correctamente"
        return False, f"Error instalando spotdl: {result.stderr}"
    except Exception as e:
        return False, str(e)


def detect_spotify_type(url: str) -> str:
    """Detecta el tipo de contenido de Spotify."""
    url_lower = url.lower()
    if "track" in url_lower:
        return "track"
    elif "playlist" in url_lower:
        return "playlist"
    elif "album" in url_lower:
        return "album"
    elif "artist" in url_lower:
        return "artist"
    return "unknown"


def search_spotify(query: str, progress_callback=None) -> tuple[bool, str]:
    """
    Busca y descarga una canción por nombre en Spotify.
    """
    audio_folder = os.path.join(DOWNLOAD_DIR, "audio")
    os.makedirs(audio_folder, exist_ok=True)

    try:
        cmd = [
            "spotdl",
            "download", query,
            "--output", audio_folder,
            "--format", "mp3",
            "--bitrate", "320k",
        ]

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )

        output_lines = []
        for line in process.stdout:
            line = line.strip()
            if line:
                output_lines.append(line)
                if progress_callback:
                    progress_callback(-1, "", "", f"spotdl: {line}")

        process.wait()

        if process.returncode == 0:
            return True, f"Descargado en: {audio_folder}"
        else:
            return False, "\n".join(output_lines[-5:])

    except FileNotFoundError:
        return False, "spotdl no está instalado. Instálalo con: pip install spotdl"
    except Exception as e:
        return False, str(e)


def download_spotify(url: str, progress_callback=None) -> tuple[bool, str]:
    """
    Descarga una canción, playlist o álbum de Spotify.
    """
    if not is_spotdl_installed():
        return False, "spotdl no está instalado.\nInstálalo con: pip install spotdl"

    content_type = detect_spotify_type(url)
    audio_folder = os.path.join(DOWNLOAD_DIR, "audio")
    os.makedirs(audio_folder, exist_ok=True)

    try:
        cmd = [
            "spotdl",
            "download", url,
            "--output", audio_folder,
            "--format", "mp3",
            "--bitrate", "320k",
        ]

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )

        output_lines = []
        for line in process.stdout:
            line = line.strip()
            if line:
                output_lines.append(line)
                if progress_callback:
                    progress_callback(-1, "", "", f"spotdl: {line}")

        process.wait()

        if process.returncode == 0:
            return True, f"{content_type.title()} descargado en: {audio_folder}"
        else:
            return False, "\n".join(output_lines[-5:])

    except FileNotFoundError:
        return False, "spotdl no encontrado en PATH"
    except Exception as e:
        return False, str(e)
