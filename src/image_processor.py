import io
import random
from PIL import Image, ImageFilter, ImageEnhance, ImageOps

def create_styled_wallpaper(raw_image_data: bytearray, output_path: str, style: str = "auto", width: int = 3840, height: int = 2160) -> bool:
    """
    Génère un fond d'écran selon différents styles artistiques.
    Styles disponibles : 'blur_center', 'side_banner', 'grayscale_bg', 'vivid_blur'.
    'auto' choisira un style au hasard.
    """
    try:
        with Image.open(io.BytesIO(raw_image_data)) as img:
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            # Sélection automatique du style si demandé
            if style == "auto":
                style = random.choice(["blur_center", "side_banner", "grayscale_bg", "vivid_blur"])

            # 1. Préparation du fond (Base)
            bg = img.resize((width, height), Image.Resampling.LANCZOS)
            
            # Application de la logique selon le style choisi
            if style == "side_banner":
                return _style_side_banner(img, bg, output_path, width, height)
            elif style == "grayscale_bg":
                return _style_grayscale_bg(img, bg, output_path, width, height)
            # elif style == "vivid_blur":
            #     return _style_vivid_blur(img, bg, output_path, width, height)
            else:
                return _style_blur_center(img, bg, output_path, width, height)

    except Exception as e:
        print(f"[Image] Erreur de traitement : {e}")
        return False

def _style_blur_center(img, bg, output_path, width, height):
    """Style classique : Fond flou sombre et cover centrée."""
    bg = bg.filter(ImageFilter.GaussianBlur(radius=80))
    bg = ImageEnhance.Brightness(bg).enhance(0.4)
    
    cover_size = int(height * 0.5)
    cover = img.resize((cover_size, cover_size), Image.Resampling.LANCZOS)
    cover = ImageOps.expand(cover, border=4, fill='white')
    
    pos = ((width - (cover_size+8)) // 2, (height - (cover_size+8)) // 2)
    bg.paste(cover, pos)
    bg.save(output_path, "JPEG", quality=95)
    return True

def _style_side_banner(img, bg, output_path, width, height):
    """Style moderne : Cover à gauche, fond flou étiré à droite."""
    bg = bg.filter(ImageFilter.GaussianBlur(radius=100))
    bg = ImageEnhance.Brightness(bg).enhance(0.3)
    
    cover_size = int(height * 0.7)
    cover = img.resize((cover_size, cover_size), Image.Resampling.LANCZOS)
    cover = ImageOps.expand(cover, border=10, fill='white')
    
    # Positionnement à gauche avec une marge
    margin = int(width * 0.1)
    pos = (margin, (height - (cover_size+20)) // 2)
    bg.paste(cover, pos)
    bg.save(output_path, "JPEG", quality=95)
    return True

def _style_grayscale_bg(img, bg, output_path, width, height):
    """Style dramatique : Fond flou en noir et blanc, cover en couleur."""
    bg = bg.convert("L").convert("RGB") # Noir et blanc
    bg = bg.filter(ImageFilter.GaussianBlur(radius=120))
    bg = ImageEnhance.Brightness(bg).enhance(0.5)
    
    cover_size = int(height * 0.5)
    cover = img.resize((cover_size, cover_size), Image.Resampling.LANCZOS)
    
    pos = ((width - cover_size) // 2, (height - cover_size) // 2)
    bg.paste(cover, pos)
    bg.save(output_path, "JPEG", quality=95)
    return True

def _style_vivid_blur(img, bg, output_path, width, height):
    """Style coloré : Fond flou très saturé sans cover centrale."""
    bg = bg.filter(ImageFilter.GaussianBlur(radius=150))
    bg = ImageEnhance.Color(bg).enhance(2.0) # Saturation boostée
    bg = ImageEnhance.Brightness(bg).enhance(0.6)
    
    bg.save(output_path, "JPEG", quality=95)
    return True