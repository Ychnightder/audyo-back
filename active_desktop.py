import sys
import asyncio
import threading
import random
import time
import ctypes
import numpy as np
from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import QPainter, QImage, QColor, QPixmap, QBrush
from PIL import Image

import src.media_manager as media_manager
import src.image_processor as image_processor
import src.system_utils as system_utils

def attach_to_desktop(hwnd):
    """
    Hack Windows pour placer la fenêtre DERRIÈRE les icônes du bureau (WorkerW injection).
    """
    progman = ctypes.windll.user32.FindWindowW("Progman", None)
    ctypes.windll.user32.SendMessageTimeoutW(progman, 0x052C, 0, 0, 0x0001, 1000, None)
    
    worker_w = None
    def enum_windows(hwnd_enum, lparam):
        nonlocal worker_w
        shell_view = ctypes.windll.user32.FindWindowExW(hwnd_enum, 0, "SHELLDLL_DefView", None)
        if shell_view:
            worker_w = ctypes.windll.user32.FindWindowExW(0, hwnd_enum, "WorkerW", None)
        return True

    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    ctypes.windll.user32.EnumWindows(WNDENUMPROC(enum_windows), 0)
    
    if worker_w:
        ctypes.windll.user32.SetParent(hwnd, worker_w)

class Particle:
    def __init__(self, w, h):
        self.reset(w, h)
        self.y = random.uniform(0, h)

    def reset(self, w, h):
        self.x = random.uniform(0, w); self.y = h + 10
        self.size = random.uniform(1, 3); self.speed = random.uniform(0.2, 0.5)
        self.opacity = random.uniform(10, 60); self.osc = random.uniform(0.01, 0.04)
        self.time = random.uniform(0, 100)

    def update(self, w, h):
        self.y -= self.speed; self.time += self.osc
        self.x += float(np.sin(self.time)) * 0.3
        if self.y < -10: self.reset(w, h)

class WallpaperWindow(QMainWindow):
    def __init__(self, screen):
        super().__init__()
        # Configuration des drapeaux pour un fond d'écran interactif
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnBottomHint | # OnBottom pour compatibilité
            Qt.WindowType.WindowTransparentForInput | # Laisse passer les clics vers les icônes
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        
        # Placement sur l'écran
        self.setGeometry(screen.geometry())
        
        self.bg_pix, self.cv_pix, self.rf_pix = None, None, None
        self.particles = [Particle(self.width(), self.height()) for _ in range(40)]
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_anim)
        self.timer.start(16) # ~60 FPS

    def update_assets(self, assets):
        """Met à jour les textures et adapte la taille au moniteur."""
        def to_q(p, fill=False):
            if not p: return None
            if fill: p = p.resize((self.width(), self.height()), Image.Resampling.LANCZOS)
            p = p.convert("RGBA")
            r, g, b, a = p.split(); p = Image.merge("RGBA", (b, g, r, a))
            return QPixmap.fromImage(QImage(p.tobytes("raw", "RGBA"), p.size[0], p.size[1], QImage.Format.Format_ARGB32))
        
        self.bg_pix = to_q(assets["background"], True)
        self.cv_pix = to_q(assets["cover"])
        self.rf_pix = to_q(assets["reflection"])
        self.update()

    def update_anim(self):
        for p in self.particles: p.update(self.width(), self.height())
        self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 1. Dessin du fond
        if self.bg_pix:
            p.drawPixmap(self.rect(), self.bg_pix)
        else:
            p.fillRect(self.rect(), QColor(15, 15, 15, 200))

        # 2. Particules
        for part in self.particles:
            p.setBrush(QBrush(QColor(255, 255, 255, part.opacity)))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(part.x, part.y), part.size, part.size)

        # 3. Pochette flottante
        if self.cv_pix:
            y_off = float(np.sin(time.time() * 0.7)) * 12
            x = (self.width() - self.cv_pix.width()) // 2
            y = (self.height() - self.cv_pix.height()) // 2 + y_off
            p.drawPixmap(x, y, self.cv_pix)
            if self.rf_pix:
                p.drawPixmap(x, y + self.cv_pix.height(), self.rf_pix)

async def check_media(windows, state):
    while state['run']:
        try:
            d = await media_manager.fetch_current_media_data()
            if d and d["track_id"] != state['id']:
                if d["image_data"]:
                    print(f"[Engine] Nouveau morceau : {d['track_id']}")
                    assets = image_processor.generate_engine_assets(d["image_data"])
                    if assets:
                        for win in windows: win.update_assets(assets)
                        state['id'] = d["track_id"]
        except Exception as e:
            print(f"[Engine] Erreur : {e}")
        await asyncio.sleep(2)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    wins = []
    for screen in app.screens():
        w = WallpaperWindow(screen)
        w.show()
        attach_to_desktop(w.winId()) # Injection derrière les icônes
        wins.append(w)
    
    st = {'run': True, 'id': ''}
    threading.Thread(target=lambda: asyncio.run(check_media(wins, st)), daemon=True).start()
    sys.exit(app.exec())