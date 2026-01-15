import ctypes
import os
import sys
import winreg
from PIL import Image, ImageDraw

def apply_wallpaper(image_path: str):
    """Applique l'image spécifiée comme fond d'écran Windows (Mode statique)."""
    try:
        if os.path.exists(image_path):
            ctypes.windll.user32.SystemParametersInfoW(20, 0, image_path, 3)
    except Exception as e:
        print(f"[System Utils] Erreur wallpaper : {e}")

def get_current_wallpaper():
    """Récupère le chemin du fond d'écran actuel."""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop")
        path, _ = winreg.QueryValueEx(key, "Wallpaper")
        return path
    except: return None

def create_default_tray_icon():
    """Génère une icône tray premium aux couleurs de la DA."""
    size = 64
    icon_img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(icon_img)
    
    color_start = (147, 39, 143) # Violet
    color_end = (0, 174, 239)   # Bleu
    
    for i in range(size):
        r = int(color_start[0] + (color_end[0] - color_start[0]) * (i / size))
        g = int(color_start[1] + (color_end[1] - color_start[1]) * (i / size))
        b = int(color_start[2] + (color_end[2] - color_start[2]) * (i / size))
        draw.line([(i, 0), (i, size)], fill=(r, g, b, 255))

    mask = Image.new('L', (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([2, 2, size-2, size-2], radius=16, fill=255)
    
    final_icon = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    final_icon.paste(icon_img, (0, 0), mask=mask)
    
    w = (255, 255, 255, 255)
    note_draw = ImageDraw.Draw(final_icon)
    note_draw.ellipse([15, 38, 28, 48], fill=w)
    note_draw.rectangle([24, 18, 28, 43], fill=w)
    note_draw.ellipse([35, 33, 48, 43], fill=w)
    note_draw.rectangle([44, 13, 48, 38], fill=w)
    note_draw.polygon([(24, 18), (44, 13), (44, 21), (24, 26)], fill=w)

    return final_icon

def is_autostart_enabled():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_READ)
        winreg.QueryValueEx(key, "MusicWallpaperSync")
        return True
    except: return False

def set_autostart(enabled: bool):
    """Gère le lancement au démarrage via le registre Windows."""
    name = "MusicWallpaperSync"
    path = f'"{os.path.realpath(sys.argv[0])}"'
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_ALL_ACCESS)
        if enabled:
            winreg.SetValueEx(key, name, 0, winreg.REG_SZ, path)
        else:
            try: winreg.DeleteValue(key, name)
            except: pass
        winreg.CloseKey(key)
        return True
    except: return False