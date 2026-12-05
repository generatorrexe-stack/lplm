"""
HERLES 3.0 — Modern GUI
Interfaz gráfica moderna con PyQt6, tema oscuro.
"""

import sys
import os
import threading

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QComboBox, QProgressBar,
    QTextEdit, QStackedWidget, QFrame, QScrollArea, QGridLayout,
    QSizePolicy, QSpacerItem, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QFileDialog
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal, QObject, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QIcon, QColor, QPalette, QPixmap

import engine
import spotify_engine


# ══════════════════════════════════════════════════════════════
# SEÑALES THREAD-SAFE
# ══════════════════════════════════════════════════════════════

class WorkerSignals(QObject):
    progress = pyqtSignal(float, str, str, str)   # percent, speed, eta, status
    finished = pyqtSignal(bool, str)               # success, message
    formats_ready = pyqtSignal(list, list, dict)   # video_fmts, audio_fmts, info
    playlist_info = pyqtSignal(dict)               # playlist info
    log = pyqtSignal(str)                          # log message


# ══════════════════════════════════════════════════════════════
# ESTILOS
# ══════════════════════════════════════════════════════════════

DARK_STYLE = """
QMainWindow {
    background-color: #0d1117;
}

QWidget {
    background-color: #0d1117;
    color: #e6edf3;
    font-family: 'Segoe UI', 'Inter', 'SF Pro Display', system-ui, sans-serif;
}

QLabel {
    color: #e6edf3;
    background: transparent;
}

QLineEdit {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 12px 16px;
    color: #e6edf3;
    font-size: 14px;
    selection-background-color: #1f6feb;
}

QLineEdit:focus {
    border: 1px solid #58a6ff;
    background-color: #1c2129;
}

QLineEdit::placeholder {
    color: #484f58;
}

QPushButton {
    background-color: #21262d;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 10px 20px;
    color: #e6edf3;
    font-size: 13px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #30363d;
    border-color: #58a6ff;
}

QPushButton:pressed {
    background-color: #1c2129;
}

QPushButton#primaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #58a6ff, stop:1 #1f6feb);
    border: none;
    color: #ffffff;
    font-size: 14px;
    padding: 12px 32px;
    border-radius: 10px;
}

QPushButton#primaryBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #79c0ff, stop:1 #58a6ff);
}

QPushButton#primaryBtn:disabled {
    background: #21262d;
    color: #484f58;
}

QPushButton#dangerBtn {
    background-color: #da3633;
    border: none;
    color: white;
}

QPushButton#dangerBtn:hover {
    background-color: #f85149;
}

QPushButton#navBtn {
    background: transparent;
    border: none;
    border-radius: 10px;
    padding: 14px 20px;
    text-align: left;
    font-size: 14px;
    color: #8b949e;
}

QPushButton#navBtn:hover {
    background-color: #161b22;
    color: #e6edf3;
}

QPushButton#navBtn:checked {
    background-color: #1f6feb;
    color: #ffffff;
}

QComboBox {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 10px 16px;
    color: #e6edf3;
    font-size: 13px;
    min-width: 150px;
}

QComboBox:hover {
    border-color: #58a6ff;
}

QComboBox::drop-down {
    border: none;
    padding-right: 12px;
}

QComboBox::down-arrow {
    width: 0;
    height: 0;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #8b949e;
}

QComboBox QAbstractItemView {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    color: #e6edf3;
    selection-background-color: #1f6feb;
    padding: 4px;
}

QProgressBar {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 6px;
    text-align: center;
    color: #e6edf3;
    font-size: 12px;
    font-weight: bold;
    min-height: 24px;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #58a6ff, stop:1 #3fb950);
    border-radius: 5px;
}

QTextEdit {
    background-color: #0d1117;
    border: 1px solid #21262d;
    border-radius: 8px;
    color: #8b949e;
    font-family: 'JetBrains Mono', 'Cascadia Code', 'Fira Code', monospace;
    font-size: 12px;
    padding: 12px;
}

QTableWidget {
    background-color: #0d1117;
    border: 1px solid #21262d;
    border-radius: 8px;
    gridline-color: #21262d;
    color: #e6edf3;
    font-size: 13px;
}

QTableWidget::item {
    padding: 8px 12px;
    border-bottom: 1px solid #21262d;
}

QTableWidget::item:selected {
    background-color: #1f6feb;
    color: white;
}

QHeaderView::section {
    background-color: #161b22;
    color: #8b949e;
    padding: 10px 12px;
    border: none;
    border-bottom: 2px solid #30363d;
    font-weight: 600;
    font-size: 12px;
    text-transform: uppercase;
}

QScrollArea {
    border: none;
    background: transparent;
}

QScrollBar:vertical {
    background: #0d1117;
    width: 8px;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background: #30363d;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #484f58;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QFrame#card {
    background-color: #161b22;
    border: 1px solid #21262d;
    border-radius: 12px;
    padding: 20px;
}

QFrame#card:hover {
    border-color: #30363d;
}

QFrame#separator {
    background-color: #21262d;
    max-height: 1px;
}

QFrame#sidebar {
    background-color: #010409;
    border-right: 1px solid #21262d;
}

QLabel#title {
    font-size: 28px;
    font-weight: 800;
    color: #e6edf3;
    background: transparent;
}

QLabel#subtitle {
    font-size: 14px;
    color: #8b949e;
    background: transparent;
}

QLabel#sectionTitle {
    font-size: 16px;
    font-weight: 700;
    color: #e6edf3;
    background: transparent;
}

QLabel#badge {
    background-color: #1f6feb;
    color: white;
    border-radius: 10px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#badgeGreen {
    background-color: #238636;
    color: white;
    border-radius: 10px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#badgeRed {
    background-color: #da3633;
    color: white;
    border-radius: 10px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#statusOk {
    color: #3fb950;
    font-weight: 600;
}

QLabel#statusError {
    color: #f85149;
    font-weight: 600;
}

QLabel#logo {
    font-size: 20px;
    font-weight: 900;
    color: #58a6ff;
    background: transparent;
}
"""


# ══════════════════════════════════════════════════════════════
# SIDEBAR BUTTON
# ══════════════════════════════════════════════════════════════

class NavButton(QPushButton):
    def __init__(self, icon_text: str, label: str, parent=None):
        super().__init__(parent)
        self.setObjectName("navBtn")
        self.setText(f"  {icon_text}   {label}")
        self.setCheckable(True)
        self.setFixedHeight(48)
        self.setCursor(Qt.CursorShape.PointingHandCursor)


# ══════════════════════════════════════════════════════════════
# CARD WIDGET
# ══════════════════════════════════════════════════════════════

class Card(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(24, 20, 24, 20)
        self.layout.setSpacing(12)


# ══════════════════════════════════════════════════════════════
# PÁGINA: DESCARGAR
# ══════════════════════════════════════════════════════════════

class DownloadPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.signals = WorkerSignals()
        self.signals.progress.connect(self._on_progress)
        self.signals.finished.connect(self._on_finished)
        self.signals.formats_ready.connect(self._on_formats_ready)
        self.signals.playlist_info.connect(self._on_playlist_info)
        self.signals.log.connect(self._on_log)

        self._current_info = None
        self._video_formats = []
        self._audio_formats = []
        self._is_downloading = False

        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        # Header
        title = QLabel("⚡ Descargar")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel("Pega una URL de YouTube, Instagram, X, TikTok o Spotify")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        # Separador
        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep)

        # URL Input
        url_card = Card()

        url_label = QLabel("🔗  URL")
        url_label.setObjectName("sectionTitle")
        url_card.layout.addWidget(url_label)

        url_row = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://youtube.com/watch?v=... o spotify:track:...")
        self.url_input.returnPressed.connect(self._on_analyze)
        url_row.addWidget(self.url_input)

        self.analyze_btn = QPushButton("🔍  Analizar")
        self.analyze_btn.setObjectName("primaryBtn")
        self.analyze_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.analyze_btn.clicked.connect(self._on_analyze)
        url_row.addWidget(self.analyze_btn)

        url_card.layout.addLayout(url_row)

        # Plataforma detectada
        self.platform_label = QLabel("")
        self.platform_label.setObjectName("subtitle")
        url_card.layout.addWidget(self.platform_label)

        layout.addWidget(url_card)

        # Opciones card
        self.options_card = Card()
        self.options_card.setVisible(False)

        options_label = QLabel("⚙️  Opciones")
        options_label.setObjectName("sectionTitle")
        self.options_card.layout.addWidget(options_label)

        opts_row = QHBoxLayout()

        # Tipo
        type_col = QVBoxLayout()
        type_lbl = QLabel("Tipo")
        type_lbl.setObjectName("subtitle")
        type_col.addWidget(type_lbl)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["🎬 Video", "🎵 Audio / MP3"])
        self.type_combo.currentIndexChanged.connect(self._on_type_changed)
        type_col.addWidget(self.type_combo)
        opts_row.addLayout(type_col)

        # Calidad
        quality_col = QVBoxLayout()
        quality_lbl = QLabel("Calidad")
        quality_lbl.setObjectName("subtitle")
        quality_col.addWidget(quality_lbl)
        self.quality_combo = QComboBox()
        quality_col.addWidget(self.quality_combo)
        opts_row.addLayout(quality_col)

        opts_row.addStretch()

        self.options_card.layout.addLayout(opts_row)

        # Info del video
        self.info_label = QLabel("")
        self.info_label.setObjectName("subtitle")
        self.info_label.setWordWrap(True)
        self.options_card.layout.addWidget(self.info_label)

        layout.addWidget(self.options_card)

        # Botón de descarga
        self.download_btn = QPushButton("⬇️  Descargar")
        self.download_btn.setObjectName("primaryBtn")
        self.download_btn.setFixedHeight(50)
        self.download_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.download_btn.clicked.connect(self._on_download)
        self.download_btn.setVisible(False)
        layout.addWidget(self.download_btn)

        # Progreso
        self.progress_card = Card()
        self.progress_card.setVisible(False)

        progress_label = QLabel("📥  Progreso")
        progress_label.setObjectName("sectionTitle")
        self.progress_card.layout.addWidget(progress_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setValue(0)
        self.progress_card.layout.addWidget(self.progress_bar)

        progress_info_row = QHBoxLayout()
        self.speed_label = QLabel("Velocidad: ...")
        self.speed_label.setObjectName("subtitle")
        progress_info_row.addWidget(self.speed_label)
        self.eta_label = QLabel("ETA: ...")
        self.eta_label.setObjectName("subtitle")
        progress_info_row.addWidget(self.eta_label)
        progress_info_row.addStretch()
        self.status_label = QLabel("")
        progress_info_row.addWidget(self.status_label)
        self.progress_card.layout.addLayout(progress_info_row)

        layout.addWidget(self.progress_card)

        # Log
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(120)
        self.log_text.setVisible(False)
        layout.addWidget(self.log_text)

        layout.addStretch()

    def _on_analyze(self):
        url = self.url_input.text().strip()
        if not url:
            return

        platform = engine.detect_platform(url)

        # Spotify va directo
        if "spotify" in url.lower() or "spotify" in platform.lower():
            self.platform_label.setText("🎵  Plataforma: Spotify")
            self.options_card.setVisible(False)
            self.download_btn.setVisible(True)
            self.download_btn.setText("⬇️  Descargar con spotdl")
            self.info_label.setText("")
            return

        if platform == "Desconocida":
            self.platform_label.setText("❌  Plataforma no reconocida")
            self.options_card.setVisible(False)
            self.download_btn.setVisible(False)
            return

        emoji_map = {"YouTube": "🔴", "Instagram": "📸", "X": "𝕏", "TikTok": "🎵"}
        emoji = emoji_map.get(platform, "🌐")
        self.platform_label.setText(f"{emoji}  Plataforma: {platform}")

        # Playlist?
        if engine.is_playlist(url):
            self.platform_label.setText(f"{emoji}  Plataforma: {platform}  •  📋 Playlist detectada")
            self._fetch_playlist_info(url)
            return

        # Analizar formatos
        self.analyze_btn.setEnabled(False)
        self.analyze_btn.setText("⏳ Analizando...")
        self.options_card.setVisible(False)
        self.download_btn.setVisible(False)

        def worker():
            try:
                info = engine.fetch_formats(url)
                video_fmts = engine.build_video_options(info)
                audio_fmts = engine.build_audio_options(info)
                self.signals.formats_ready.emit(video_fmts, audio_fmts, info)
            except Exception as e:
                self.signals.log.emit(f"❌ Error: {e}")
                self.signals.formats_ready.emit([], [], {})

        threading.Thread(target=worker, daemon=True).start()

    def _fetch_playlist_info(self, url):
        self.analyze_btn.setEnabled(False)
        self.analyze_btn.setText("⏳ Analizando playlist...")

        def worker():
            try:
                info = engine.fetch_playlist_info(url)
                self.signals.playlist_info.emit(info)
            except Exception as e:
                self.signals.log.emit(f"❌ Error: {e}")
                self.signals.playlist_info.emit({})

        threading.Thread(target=worker, daemon=True).start()

    def _on_playlist_info(self, info):
        self.analyze_btn.setEnabled(True)
        self.analyze_btn.setText("🔍  Analizar")

        if not info:
            return

        entries = info.get("entries") or []
        title = info.get("title", "Playlist")

        self.options_card.setVisible(True)
        self._current_info = info
        self._is_playlist = True

        self.info_label.setText(f"📋 {title}  •  {len(entries)} videos")

        self.type_combo.setCurrentIndex(0)
        self.quality_combo.clear()
        self.quality_combo.addItems([
            "🏆 Mejor calidad",
            "1080p (Full HD)",
            "720p (HD)",
            "480p (SD)",
        ])

        self.download_btn.setVisible(True)
        self.download_btn.setText(f"⬇️  Descargar {len(entries)} videos")

    def _on_formats_ready(self, video_fmts, audio_fmts, info):
        self.analyze_btn.setEnabled(True)
        self.analyze_btn.setText("🔍  Analizar")
        self._current_info = info
        self._video_formats = video_fmts
        self._audio_formats = audio_fmts
        self._is_playlist = False

        if not info:
            return

        self.options_card.setVisible(True)
        self.download_btn.setVisible(True)
        self.download_btn.setText("⬇️  Descargar")

        title = info.get("title", "?")
        duration = info.get("duration", 0)
        mins = int(duration // 60)
        secs = int(duration % 60)
        self.info_label.setText(f"🎬 {title}  •  {mins}:{secs:02d}")

        self._populate_quality()

    def _on_type_changed(self, idx):
        self._populate_quality()

    def _populate_quality(self):
        self.quality_combo.clear()

        if hasattr(self, '_is_playlist') and self._is_playlist:
            self.quality_combo.addItems([
                "🏆 Mejor calidad",
                "1080p (Full HD)",
                "720p (HD)",
                "480p (SD)",
            ])
            return

        if self.type_combo.currentIndex() == 0:  # Video
            for fmt in self._video_formats:
                h = fmt.get("height", 0)
                fps = fmt.get("fps") or ""
                size = fmt.get("filesize") or fmt.get("filesize_approx")
                size_str = f" • ~{engine.format_size(size)}" if size else ""
                fps_str = f" • {fps}fps" if fps else ""
                self.quality_combo.addItem(
                    f"{engine.label_for_height(h)}{fps_str}{size_str}",
                    userData=fmt
                )
        else:  # Audio
            for fmt in self._audio_formats:
                codec = (fmt.get("acodec") or "-").split(".")[0]
                abr = fmt.get("abr")
                size = fmt.get("filesize") or fmt.get("filesize_approx")
                abr_str = f"{abr:.0f} kbps" if abr else "N/A"
                size_str = f" • ~{engine.format_size(size)}" if size else ""
                self.quality_combo.addItem(
                    f"{codec} • {abr_str}{size_str}",
                    userData=fmt
                )

    def _on_download(self):
        url = self.url_input.text().strip()
        if not url:
            return

        self.download_btn.setEnabled(False)
        self.download_btn.setText("⏳ Descargando...")
        self.progress_card.setVisible(True)
        self.progress_bar.setValue(0)
        self.log_text.setVisible(True)
        self.log_text.clear()
        self._is_downloading = True

        # Spotify
        if "spotify" in url.lower():
            def worker():
                def cb(pct, spd, eta, status):
                    self.signals.progress.emit(pct, spd, eta, status)
                success, msg = spotify_engine.download_spotify(url, progress_callback=cb)
                self.signals.finished.emit(success, msg)
            threading.Thread(target=worker, daemon=True).start()
            return

        media_type = "video" if self.type_combo.currentIndex() == 0 else "audio"

        # Playlist
        if hasattr(self, '_is_playlist') and self._is_playlist:
            quality_map = {0: "best", 1: "1080", 2: "720", 3: "480"}
            quality = quality_map.get(self.quality_combo.currentIndex(), "best")

            def worker():
                def cb(pct, spd, eta, status):
                    self.signals.progress.emit(pct, spd, eta, status)
                success, msg = engine.download_playlist(url, media_type, quality, progress_callback=cb)
                self.signals.finished.emit(success, msg)
            threading.Thread(target=worker, daemon=True).start()
            return

        # Single
        fmt = self.quality_combo.currentData()
        format_id = fmt.get("format_id") if fmt else None

        def worker():
            def cb(pct, spd, eta, status):
                self.signals.progress.emit(pct, spd, eta, status)
            success, msg = engine.download_single(url, media_type, format_id, progress_callback=cb)
            self.signals.finished.emit(success, msg)

        threading.Thread(target=worker, daemon=True).start()

    def _on_progress(self, percent, speed, eta, status):
        if status == "downloading":
            self.progress_bar.setValue(int(percent))
            self.speed_label.setText(f"Velocidad: {speed}")
            self.eta_label.setText(f"ETA: {eta}")
            self.status_label.setText("⬇️ Descargando")
            self.status_label.setObjectName("badge")
            self.status_label.setStyleSheet("")  # trigger refresh
        elif status == "finished":
            self.progress_bar.setValue(100)
            self.status_label.setText("✅ Completado")
            self.status_label.setObjectName("badgeGreen")
            self.status_label.setStyleSheet("")
        elif "spotdl:" in status:
            self.log_text.append(status)
            self.progress_bar.setRange(0, 0)  # indeterminate

    def _on_finished(self, success, message):
        self._is_downloading = False
        self.download_btn.setEnabled(True)
        self.download_btn.setText("⬇️  Descargar")
        self.progress_bar.setRange(0, 100)

        if success:
            self.progress_bar.setValue(100)
            self.status_label.setText("✅ Completado")
            self.status_label.setObjectName("badgeGreen")
            self.status_label.setStyleSheet("")
            self.log_text.append(f"\n✅ {message}")
        else:
            self.progress_bar.setValue(0)
            self.status_label.setText("❌ Error")
            self.status_label.setObjectName("badgeRed")
            self.status_label.setStyleSheet("")
            self.log_text.append(f"\n❌ {message}")

    def _on_log(self, msg):
        self.log_text.setVisible(True)
        self.log_text.append(msg)
        if "Error" in msg or "❌" in msg:
            self.analyze_btn.setEnabled(True)
            self.analyze_btn.setText("🔍  Analizar")


# ══════════════════════════════════════════════════════════════
# PÁGINA: BATCH
# ══════════════════════════════════════════════════════════════

class BatchPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.signals = WorkerSignals()
        self.signals.progress.connect(self._on_progress)
        self.signals.finished.connect(self._on_finished)
        self.signals.log.connect(self._on_log)

        self._urls = []
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        title = QLabel("📦 Descarga por Lotes")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel("Pega múltiples URLs (una por línea). Mezcla de plataformas permitida.")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep)

        card = Card()

        self.urls_input = QTextEdit()
        self.urls_input.setPlaceholderText(
            "https://youtube.com/watch?v=abc123\n"
            "https://www.tiktok.com/@user/video/123\n"
            "https://x.com/user/status/456\n"
            "https://open.spotify.com/track/789"
        )
        self.urls_input.setMinimumHeight(150)
        card.layout.addWidget(self.urls_input)

        opts_row = QHBoxLayout()

        type_lbl = QLabel("Tipo por defecto:")
        type_lbl.setObjectName("subtitle")
        opts_row.addWidget(type_lbl)

        self.type_combo = QComboBox()
        self.type_combo.addItems(["🎬 Video (mejor calidad)", "🎵 Audio / MP3"])
        opts_row.addWidget(self.type_combo)

        opts_row.addStretch()

        self.count_label = QLabel("0 URLs")
        self.count_label.setObjectName("badge")
        opts_row.addWidget(self.count_label)

        card.layout.addLayout(opts_row)

        layout.addWidget(card)

        self.urls_input.textChanged.connect(self._update_count)

        # Botón
        self.batch_btn = QPushButton("🚀  Iniciar descarga por lotes")
        self.batch_btn.setObjectName("primaryBtn")
        self.batch_btn.setFixedHeight(50)
        self.batch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.batch_btn.clicked.connect(self._on_batch)
        layout.addWidget(self.batch_btn)

        # Progreso
        self.progress_card = Card()
        self.progress_card.setVisible(False)

        self.batch_progress = QLabel("")
        self.batch_progress.setObjectName("sectionTitle")
        self.progress_card.layout.addWidget(self.batch_progress)

        self.progress_bar = QProgressBar()
        self.progress_card.layout.addWidget(self.progress_bar)

        layout.addWidget(self.progress_card)

        # Log
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(200)
        self.log_text.setVisible(False)
        layout.addWidget(self.log_text)

        layout.addStretch()

    def _update_count(self):
        text = self.urls_input.toPlainText().strip()
        urls = [u.strip() for u in text.split("\n") if u.strip()]
        self.count_label.setText(f"{len(urls)} URLs")

    def _on_batch(self):
        text = self.urls_input.toPlainText().strip()
        urls = [u.strip() for u in text.split("\n") if u.strip()]

        if not urls:
            return

        self._urls = urls
        self.batch_btn.setEnabled(False)
        self.batch_btn.setText("⏳ Descargando...")
        self.progress_card.setVisible(True)
        self.log_text.setVisible(True)
        self.log_text.clear()
        self.progress_bar.setMaximum(len(urls))
        self.progress_bar.setValue(0)

        media_type = "video" if self.type_combo.currentIndex() == 0 else "audio"

        def worker():
            total = len(urls)
            success = 0
            for i, url in enumerate(urls, 1):
                self.signals.log.emit(f"\n━━━ [{i}/{total}] {url}")
                try:
                    if "spotify" in url.lower():
                        ok, msg = spotify_engine.download_spotify(url)
                    else:
                        ok, msg = engine.download_single(url, media_type)
                    if ok:
                        success += 1
                        self.signals.log.emit(f"  ✅ {msg}")
                    else:
                        self.signals.log.emit(f"  ❌ {msg}")
                except Exception as e:
                    self.signals.log.emit(f"  ❌ Error: {e}")

                self.signals.progress.emit(i / total * 100, "", "", f"{i}/{total}")

            self.signals.finished.emit(True, f"✅ {success}/{total} completados")

        threading.Thread(target=worker, daemon=True).start()

    def _on_progress(self, percent, speed, eta, status):
        parts = status.split("/")
        if len(parts) == 2:
            self.progress_bar.setValue(int(parts[0]))
        self.batch_progress.setText(f"📥 Descargando {status}")

    def _on_finished(self, success, message):
        self.batch_btn.setEnabled(True)
        self.batch_btn.setText("🚀  Iniciar descarga por lotes")
        self.log_text.append(f"\n{'='*40}\n{message}")
        self.batch_progress.setText(message)

    def _on_log(self, msg):
        self.log_text.append(msg)


# ══════════════════════════════════════════════════════════════
# PÁGINA: MIS DESCARGAS
# ══════════════════════════════════════════════════════════════

class DownloadsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()

        title = QLabel("📁 Mis Descargas")
        title.setObjectName("title")
        header.addWidget(title)

        header.addStretch()

        refresh_btn = QPushButton("🔄 Actualizar")
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.clicked.connect(self.refresh)
        header.addWidget(refresh_btn)

        open_btn = QPushButton("📂 Abrir carpeta")
        open_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        open_btn.clicked.connect(self._open_folder)
        header.addWidget(open_btn)

        layout.addLayout(header)

        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep)

        # Stats grid
        self.stats_layout = QHBoxLayout()
        self.stats_layout.setSpacing(12)
        layout.addLayout(self.stats_layout)

        # Files table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Archivo", "Plataforma", "Tipo", "Tamaño"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh()

    def refresh(self):
        # Stats
        while self.stats_layout.count():
            item = self.stats_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        stats = engine.get_download_stats()
        emoji_map = {"YouTube": "🔴", "Instagram": "📸", "X": "𝕏", "TikTok": "🎵", "Spotify": "💚"}

        for platform, counts in stats.items():
            card = Card()
            card.setFixedHeight(100)

            emoji = emoji_map.get(platform, "📁")
            plat_label = QLabel(f"{emoji} {platform}")
            plat_label.setObjectName("sectionTitle")
            card.layout.addWidget(plat_label)

            count_label = QLabel(f"🎬 {counts['video']}  •  🎵 {counts['audio']}")
            count_label.setObjectName("subtitle")
            card.layout.addWidget(count_label)

            self.stats_layout.addWidget(card)

        # Files
        files = engine.get_downloaded_files()
        self.table.setRowCount(len(files))

        for i, f in enumerate(files):
            self.table.setItem(i, 0, QTableWidgetItem(f["name"]))
            self.table.setItem(i, 1, QTableWidgetItem(f["platform"]))
            self.table.setItem(i, 2, QTableWidgetItem(f["type"]))
            self.table.setItem(i, 3, QTableWidgetItem(f["size_str"]))

    def _open_folder(self):
        import subprocess
        path = engine.DOWNLOAD_DIR
        os.makedirs(path, exist_ok=True)
        try:
            subprocess.Popen(["xdg-open", path])
        except Exception:
            pass


# ══════════════════════════════════════════════════════════════
# PÁGINA: ACERCA DE
# ══════════════════════════════════════════════════════════════

class AboutPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)

        title = QLabel("ℹ️  Acerca de")
        title.setObjectName("title")
        layout.addWidget(title)

        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep)

        card = Card()

        logo = QLabel("HERLES 3.0")
        logo.setObjectName("logo")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card.layout.addWidget(logo)

        desc = QLabel("Multi-Platform Media Downloader")
        desc.setObjectName("subtitle")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card.layout.addWidget(desc)

        sep2 = QFrame()
        sep2.setObjectName("separator")
        sep2.setFrameShape(QFrame.Shape.HLine)
        card.layout.addWidget(sep2)

        platforms_text = (
            "✔ YouTube (videos, shorts, playlists)\n"
            "✔ Instagram (reels, posts)\n"
            "✔ X / Twitter\n"
            "✔ TikTok\n"
            "✔ Spotify (canciones, álbumes, playlists)\n\n"
            "🎬 Video — formatos reales por video\n"
            "🎵 Audio — MP3 320kbps\n\n"
            "Engine: yt-dlp + spotdl\n"
            "Media: FFmpeg\n"
            "GUI: PyQt6\n"
            "Cookies: Firefox (anti-bot bypass)"
        )

        info = QLabel(platforms_text)
        info.setObjectName("subtitle")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card.layout.addWidget(info)

        layout.addWidget(card)

        # Spotdl status
        status_card = Card()
        status_title = QLabel("🔧 Estado de dependencias")
        status_title.setObjectName("sectionTitle")
        status_card.layout.addWidget(status_title)

        import shutil
        spotdl_ok = shutil.which("spotdl") is not None
        ffmpeg_ok = shutil.which("ffmpeg") is not None

        deps = [
            ("yt-dlp", True),
            ("FFmpeg", ffmpeg_ok),
            ("spotdl", spotdl_ok),
            ("PyQt6", True),
        ]

        for name, installed in deps:
            row = QHBoxLayout()
            row.addWidget(QLabel(f"  {name}"))
            status = QLabel("✅ Instalado" if installed else "❌ No instalado")
            status.setObjectName("statusOk" if installed else "statusError")
            row.addWidget(status)
            row.addStretch()
            status_card.layout.addLayout(row)

        if not spotdl_ok:
            install_btn = QPushButton("📦 Instalar spotdl")
            install_btn.setObjectName("primaryBtn")
            install_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            install_btn.clicked.connect(self._install_spotdl)
            status_card.layout.addWidget(install_btn)
            self._install_btn = install_btn

        layout.addWidget(status_card)
        layout.addStretch()

    def _install_spotdl(self):
        self._install_btn.setEnabled(False)
        self._install_btn.setText("⏳ Instalando...")

        def worker():
            ok, msg = spotify_engine.install_spotdl()
            # Rebuild UI on main thread
            from PyQt6.QtCore import QMetaObject, Q_ARG
            # Simple approach: just show message box
            self._install_btn.setEnabled(True)
            self._install_btn.setText("✅ Instalado" if ok else "❌ Error")

        threading.Thread(target=worker, daemon=True).start()


# ══════════════════════════════════════════════════════════════
# VENTANA PRINCIPAL
# ══════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("HERLES 3.0 — Multi-Platform Downloader")
        self.setMinimumSize(1000, 700)
        self.resize(1100, 750)

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ── SIDEBAR ──
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 20, 12, 20)
        sidebar_layout.setSpacing(4)

        # Logo
        logo_label = QLabel("⚡ HERLES")
        logo_label.setObjectName("logo")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(logo_label)

        version = QLabel("v3.0")
        version.setObjectName("subtitle")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(version)

        sidebar_layout.addSpacing(24)

        # Nav buttons
        self.nav_buttons = []
        nav_items = [
            ("⚡", "Descargar"),
            ("📦", "Lotes"),
            ("📁", "Mis Descargas"),
            ("ℹ️", "Acerca de"),
        ]

        for icon, label in nav_items:
            btn = NavButton(icon, label)
            btn.clicked.connect(self._on_nav)
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        sidebar_layout.addStretch()

        # Plataformas
        platforms_label = QLabel("PLATAFORMAS")
        platforms_label.setObjectName("subtitle")
        platforms_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(platforms_label)

        for p in ["🔴 YouTube", "📸 Instagram", "𝕏  X/Twitter", "🎵 TikTok", "💚 Spotify"]:
            lbl = QLabel(f"  {p}")
            lbl.setObjectName("subtitle")
            sidebar_layout.addWidget(lbl)

        sidebar_layout.addSpacing(12)

        main_layout.addWidget(sidebar)

        # ── PAGES ──
        self.stack = QStackedWidget()

        self.download_page = DownloadPage()
        self.batch_page = BatchPage()
        self.downloads_page = DownloadsPage()
        self.about_page = AboutPage()

        self.stack.addWidget(self.download_page)
        self.stack.addWidget(self.batch_page)
        self.stack.addWidget(self.downloads_page)
        self.stack.addWidget(self.about_page)

        main_layout.addWidget(self.stack)

        # Seleccionar primera página
        self.nav_buttons[0].setChecked(True)

    def _on_nav(self):
        sender = self.sender()
        idx = self.nav_buttons.index(sender)

        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == idx)

        self.stack.setCurrentIndex(idx)


# ══════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════

def main():
    os.makedirs(engine.DOWNLOAD_DIR, exist_ok=True)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Dark palette base
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor("#0d1117"))
    palette.setColor(QPalette.ColorRole.WindowText, QColor("#e6edf3"))
    palette.setColor(QPalette.ColorRole.Base, QColor("#0d1117"))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor("#161b22"))
    palette.setColor(QPalette.ColorRole.Text, QColor("#e6edf3"))
    palette.setColor(QPalette.ColorRole.Button, QColor("#21262d"))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor("#e6edf3"))
    palette.setColor(QPalette.ColorRole.Highlight, QColor("#1f6feb"))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
    app.setPalette(palette)

    app.setStyleSheet(DARK_STYLE)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
