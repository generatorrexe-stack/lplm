import os
import yt_dlp

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich import box


console = Console()

DOWNLOAD_DIR = "downloads"

PLATFORMS = {
    "youtube.com": "YouTube",
    "youtu.be": "YouTube",
    "instagram.com": "Instagram",
    "x.com": "X",
    "twitter.com": "X",
}


# ============================================================
# BANNER
# ============================================================

def banner():

    console.clear()

    logo = r"""
██╗  ██╗███████╗██████╗ ██╗     ███████╗███████╗
██║  ██║██╔════╝██╔══██╗██║     ██╔════╝██╔════╝
███████║█████╗  ██████╔╝██║     █████╗  ███████╗
██╔══██║██╔══╝  ██╔══██╗██║     ██╔══╝  ╚════██║
██║  ██║███████╗██║  ██║███████╗███████╗███████║
╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝
"""

    print(
        Panel(
            logo,
            title="[bold bright_cyan]HERLES 2.0[/bold bright_cyan]",
            subtitle="[bold magenta]MULTI-PLATFORM DOWNLOADER[/bold magenta]",
            border_style="bright_cyan",
            box=box.DOUBLE,
        )
    )

    console.print(
        "[bold cyan]X[/bold cyan] • "
        "[bold magenta]Instagram[/bold magenta] • "
        "[bold red]YouTube[/bold red]",
        justify="center",
    )

    console.print(
        "[dim]Powered by yt-dlp + FFmpeg — formatos reales, sin inventar calidades[/dim]\n",
        justify="center",
    )


# ============================================================
# DETECTAR PLATAFORMA
# ============================================================

def detect_platform(url):

    url = url.lower()

    for domain, platform in PLATFORMS.items():

        if domain in url:
            return platform

    return "Desconocida"


# ============================================================
# CARPETAS
# ============================================================

def create_folder(platform, media_type):

    folder = os.path.join(
        DOWNLOAD_DIR,
        platform,
        media_type
    )

    os.makedirs(folder, exist_ok=True)

    return folder


# ============================================================
# HELPERS DE FORMATO
# ============================================================

def format_size(num_bytes):

    if not num_bytes:
        return "N/A"

    for unit in ["B", "KB", "MB", "GB"]:

        if num_bytes < 1024:
            return f"{num_bytes:.0f} {unit}" if unit == "B" else f"{num_bytes:.1f} {unit}"

        num_bytes /= 1024

    return f"{num_bytes:.1f} TB"


def label_for_height(height):

    labels = {
        2160: "2160p (4K)",
        1440: "1440p (2K)",
        1080: "1080p (Full HD)",
        720: "720p (HD)",
        480: "480p (SD)",
        360: "360p",
        240: "240p",
        144: "144p",
    }

    return labels.get(height, f"{height}p")


# ============================================================
# CONSULTAR FORMATOS REALES
# ============================================================

def fetch_formats(url):

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "skip_download": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    return info


def build_video_options(info):
    """
    Agrupa los formatos de video reales por altura (height),
    quedándose con el de mayor fps/tbr por resolución.
    """

    formats = info.get("formats", []) or []

    by_height = {}

    for fmt in formats:

        height = fmt.get("height")
        vcodec = fmt.get("vcodec")

        if not height or vcodec in (None, "none"):
            continue

        current = by_height.get(height)

        score = fmt.get("tbr") or 0

        if current is None or score > (current.get("tbr") or 0):
            by_height[height] = fmt

    ordered = sorted(by_height.values(), key=lambda f: f.get(
        "height", 0), reverse=True)

    return ordered


def build_audio_options(info):

    formats = info.get("formats", []) or []

    audio_only = [
        f for f in formats
        if f.get("vcodec") in (None, "none") and f.get("acodec") not in (None, "none")
    ]

    audio_only.sort(key=lambda f: f.get("abr") or 0, reverse=True)

    return audio_only


# ============================================================
# ELEGIR TIPO
# ============================================================

def choose_media_type():

    console.print(
        Panel(
            "[bold cyan]1[/bold cyan] 🎬 Video\n"
            "[bold cyan]2[/bold cyan] 🎵 Audio / MP3",

            title="TIPO DE DESCARGA",

            border_style="bright_magenta"
        )
    )

    return Prompt.ask(
        "Selecciona",
        choices=["1", "2"],
        default="1"
    )


# ============================================================
# ELEGIR FORMATO DE VIDEO (REAL)
# ============================================================

def choose_video_format(video_formats):

    if not video_formats:
        console.print(
            "[bold red]✗ No se encontraron formatos de video.[/bold red]")
        return None

    table = Table(title="🎬 FORMATOS DISPONIBLES", box=box.ROUNDED)

    table.add_column("#")
    table.add_column("Calidad")
    table.add_column("FPS")
    table.add_column("Codec")
    table.add_column("Tamaño")

    for idx, fmt in enumerate(video_formats, start=1):

        height = fmt.get("height", 0)
        fps = fmt.get("fps") or "-"
        vcodec = (fmt.get("vcodec") or "-").split(".")[0]
        size = fmt.get("filesize") or fmt.get("filesize_approx")

        table.add_row(
            str(idx),
            label_for_height(height),
            str(fps),
            vcodec,
            f"~{format_size(size)}" if size else "N/A",
        )

    console.print(table)

    choices = [str(i) for i in range(1, len(video_formats) + 1)]

    selection = Prompt.ask(
        "Selecciona calidad",
        choices=choices,
        default="1"
    )

    return video_formats[int(selection) - 1]


def choose_audio_format(audio_formats):

    if not audio_formats:
        # Sin pistas de audio-only listadas: usamos bestaudio genérico
        return None

    table = Table(title="🎵 FORMATOS DE AUDIO", box=box.ROUNDED)

    table.add_column("#")
    table.add_column("Codec")
    table.add_column("Bitrate")
    table.add_column("Tamaño")

    for idx, fmt in enumerate(audio_formats, start=1):

        acodec = (fmt.get("acodec") or "-").split(".")[0]
        abr = fmt.get("abr")
        size = fmt.get("filesize") or fmt.get("filesize_approx")

        table.add_row(
            str(idx),
            acodec,
            f"{abr:.0f} kbps" if abr else "N/A",
            f"~{format_size(size)}" if size else "N/A",
        )

    console.print(table)

    choices = [str(i) for i in range(1, len(audio_formats) + 1)]

    selection = Prompt.ask(
        "Selecciona calidad de audio",
        choices=choices,
        default="1"
    )

    return audio_formats[int(selection) - 1]


# ============================================================
# OPCIONES YTDLP
# ============================================================

def build_download_options(platform, media_type, folder, video_fmt=None, audio_fmt=None):

    if media_type == "audio":

        format_selector = audio_fmt["format_id"] if audio_fmt else "bestaudio/best"

        return {
            "format": format_selector,

            "outtmpl": os.path.join(folder, "%(title)s.%(ext)s"),

            "noplaylist": True,

            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ],

            "quiet": False,
            "no_warnings": False,
            "restrictfilenames": True,
        }

    # VIDEO: combinamos el format_id elegido con la mejor pista de audio disponible
    video_id = video_fmt["format_id"]
    format_selector = f"{video_id}+bestaudio/best"

    return {

        "format": format_selector,

        "merge_output_format": "mp4",

        "outtmpl": os.path.join(folder, "%(title)s.%(ext)s"),

        "noplaylist": True,

        "quiet": False,
        "no_warnings": False,
        "restrictfilenames": True,
    }


# ============================================================
# DESCARGAR
# ============================================================

def download_video(url):

    platform = detect_platform(url)

    if platform == "Desconocida":

        console.print("[bold red]✗ Plataforma no reconocida.[/bold red]")
        return False

    console.print(f"\n[bold cyan]Plataforma:[/bold cyan] {platform}")

    try:
        console.print("[dim]Consultando formatos disponibles...[/dim]")
        info = fetch_formats(url)

    except KeyboardInterrupt:
        raise

    except Exception as error:
        console.print(
            f"\n[bold red]✗ ERROR AL CONSULTAR FORMATOS[/bold red]\n{error}")
        return False

    media_choice = choose_media_type()
    media_type = "video" if media_choice == "1" else "audio"

    video_fmt = None
    audio_fmt = None

    if media_type == "video":

        video_formats = build_video_options(info)
        video_fmt = choose_video_format(video_formats)

        if video_fmt is None:
            return False

    else:

        audio_formats = build_audio_options(info)
        audio_fmt = choose_audio_format(audio_formats)

    folder = create_folder(platform, media_type)

    options = build_download_options(
        platform,
        media_type,
        folder,
        video_fmt=video_fmt,
        audio_fmt=audio_fmt,
    )

    resumen = f"[bold]Plataforma:[/bold] {
        platform}\n[bold]Tipo:[/bold] {media_type.upper()}\n"

    if video_fmt:
        resumen += f"[bold]Calidad:[/bold] {
            label_for_height(video_fmt.get('height', 0))}\n"

    if audio_fmt:
        resumen += f"[bold]Audio:[/bold] {
            (audio_fmt.get('acodec') or '-').split('.')[0]}\n"

    resumen += f"[bold]Destino:[/bold] {options['outtmpl']}"

    console.print(
        Panel(resumen, title="DOWNLOAD CONFIG", border_style="green"))

    try:

        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])

        console.print("\n[bold green]✓ DESCARGA COMPLETADA[/bold green]")
        return True

    except KeyboardInterrupt:
        raise

    except Exception as error:

        console.print(f"\n[bold red]✗ ERROR[/bold red]\n{error}")
        return False


# ============================================================
# MULTIPLES DESCARGAS
# ============================================================

def multiple_download():

    banner()

    console.print(
        Panel(
            "Pega las URLs una por una.\n"
            "Puedes mezclar YouTube, Instagram y X.\n\n"
            "[bold red]Escribe FIN para terminar.[/bold red]",

            title="⚡ BATCH DOWNLOADER",

            border_style="bright_magenta",
        )
    )

    total = 0
    success = 0

    while True:

        try:
            url = Prompt.ask("\n[bold cyan]🔗 URL[/bold cyan]").strip()

        except KeyboardInterrupt:
            console.print("\n[yellow]⚠ Interrumpido por el usuario.[/yellow]")
            break

        if url.lower() == "fin":
            break

        if not url:
            console.print("[yellow]⚠ URL vacía.[/yellow]")
            continue

        total += 1

        console.print(f"\n[bold blue]━━━━━━━━ VIDEO #{
                      total} ━━━━━━━━[/bold blue]")

        try:
            if download_video(url):
                success += 1

        except KeyboardInterrupt:
            console.print(
                "\n[yellow]⚠ Descarga cancelada, volviendo al menú de batch.[/yellow]")
            continue

    console.print(
        Panel(
            f"[bold]Procesados:[/bold] {total}\n"
            f"[bold green]Correctos:[/bold green] {success}\n"
            f"[bold red]Fallidos:[/bold red] {total - success}",

            title="📊 RESUMEN",

            border_style="green",
        )
    )

    Prompt.ask("\nPresiona ENTER para continuar", default="")


# ============================================================
# MOSTRAR DESCARGAS
# ============================================================

def show_downloads():

    banner()

    table = Table(title="📁 HERLES DOWNLOADS", box=box.ROUNDED)

    table.add_column("Plataforma", style="cyan")
    table.add_column("Video", justify="center")
    table.add_column("Audio", justify="center")

    for platform in ["YouTube", "Instagram", "X"]:

        video_folder = os.path.join(DOWNLOAD_DIR, platform, "video")
        audio_folder = os.path.join(DOWNLOAD_DIR, platform, "audio")

        videos = len(os.listdir(video_folder)) if os.path.exists(
            video_folder) else 0
        audios = len(os.listdir(audio_folder)) if os.path.exists(
            audio_folder) else 0

        table.add_row(platform, str(videos), str(audios))

    console.print(table)

    Prompt.ask("\nPresiona ENTER para continuar", default="")


# ============================================================
# MENU
# ============================================================

def main():

    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    while True:

        try:

            banner()

            console.print(
                Panel(
                    "[bold cyan]1[/bold cyan]  ⚡ Descargar\n"
                    "[bold cyan]2[/bold cyan]  📁 Mis descargas\n"
                    "[bold cyan]3[/bold cyan]  ℹ️  Información\n"
                    "[bold cyan]4[/bold cyan]  🚪 Salir",

                    title="MAIN MENU",

                    border_style="bright_blue",

                    box=box.ROUNDED,
                )
            )

            option = Prompt.ask(
                "\nSelecciona",
                choices=["1", "2", "3", "4"],
                default="1"
            )

            if option == "1":
                multiple_download()

            elif option == "2":
                show_downloads()

            elif option == "3":

                banner()

                console.print(
                    Panel(
                        "[bold cyan]HERLES 2.0[/bold cyan]\n\n"
                        "Multi-platform downloader\n\n"
                        "✔ YouTube\n"
                        "✔ Instagram\n"
                        "✔ X / Twitter\n\n"
                        "🎬 Video (formatos reales por video)\n"
                        "🎵 MP3\n\n"
                        "Las calidades mostradas son las que el video\n"
                        "realmente ofrece (yt-dlp consulta cada URL).\n\n"
                        "Engine: yt-dlp\n"
                        "Media: FFmpeg",

                        title="ABOUT",

                        border_style="bright_cyan"
                    )
                )

                Prompt.ask("\nPresiona ENTER para continuar", default="")

            elif option == "4":

                console.clear()

                console.print(
                    Panel(
                        "[bold cyan]HERLES[/bold cyan]\n\n"
                        "🔥 Hasta luego.",

                        border_style="bright_magenta",
                        box=box.DOUBLE
                    )
                )

                break

        except KeyboardInterrupt:

            console.print(
                "\n[yellow]⚠ Volviendo al menú principal...[/yellow]")
            continue


if __name__ == "__main__":
    main()
