import ctypes
from PIL import Image, ImageDraw

def apply_wallpaper(image_path: str):
    """Applique l'image spécifiée comme fond d'écran Windows."""
    try:
        # SPI_SETDESKWALLPAPER = 20
        ctypes.windll.user32.SystemParametersInfoW(20, 0, image_path, 3)
    except Exception as e:
        print(f"[System] Erreur wallpaper : {e}")

def create_default_tray_icon():
    """Génère une icône tray premium aux couleurs de la DA (Dégradé Violet/Bleu)."""
    size = 64
    # Création d'une image avec transparence (RGBA)
    icon_img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(icon_img)
    
    # Couleurs de la DA
    color_start = (147, 39, 143) # Violet
    color_end = (0, 174, 239)   # Bleu électrique
    
    # Étape 1 : Création du fond avec dégradé
    for i in range(size):
        # Interpolation pour le dégradé horizontal
        r = int(color_start[0] + (color_end[0] - color_start[0]) * (i / size))
        g = int(color_start[1] + (color_end[1] - color_start[1]) * (i / size))
        b = int(color_start[2] + (color_end[2] - color_start[2]) * (i / size))
        draw.line([(i, 0), (i, size)], fill=(r, g, b, 255))

    # Arrondir les coins pour un look "App Icon" moderne
    mask = Image.new('L', (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([2, 2, size-2, size-2], radius=16, fill=255)
    
    final_icon = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    final_icon.paste(icon_img, (0, 0), mask=mask)

    # Étape 2 : Dessiner la double note de musique (Silhouette blanche)
    note_draw = ImageDraw.Draw(final_icon)
    w = (255, 255, 255, 255) # Blanc pur
    
    # Note gauche
    note_draw.ellipse([15, 38, 28, 48], fill=w) # Tête
    note_draw.rectangle([24, 18, 28, 43], fill=w) # Hampe
    
    # Note droite
    note_draw.ellipse([35, 33, 48, 43], fill=w) # Tête
    note_draw.rectangle([44, 13, 48, 38], fill=w) # Hampe
    
    # Barre de liaison supérieure (斜め - inclinée)
    note_draw.polygon([(24, 18), (44, 13), (44, 21), (24, 26)], fill=w)

    return final_icon