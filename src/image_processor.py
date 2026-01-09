import io
import random
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageOps, ImageDraw

def generate_engine_assets(raw_image_data, width=1920, height=1080):
    """
    Génère les composants graphiques séparés pour le moteur animé.
    Cette fonction est appelée par active_desktop.py.
    """
    if raw_image_data is None:
        return None
        
    try:
        data = bytearray(raw_image_data)
        with Image.open(io.BytesIO(data)) as img:
            if img.mode != "RGB":
                img = img.convert("RGB")
            
            # 1. Fond flou assombri (Qualité Lanczos)
            bg = img.resize((width, height), Image.Resampling.LANCZOS)
            bg = bg.filter(ImageFilter.GaussianBlur(radius=80))
            bg = ImageEnhance.Brightness(bg).enhance(0.4)
            
            # 2. Pochette avec Simulation HD
            cover_size = int(height * 0.5)
            cover = prepare_cover_hd_sim(img, cover_size)
            cover = ImageOps.expand(cover, border=4, fill='white')
            
            # 3. Reflet miroir dégradé
            reflection = add_reflection(cover)
            
            return {
                "background": bg,
                "cover": cover,
                "reflection": reflection
            }
    except Exception as e:
        print(f"[ImageProcessor] Erreur Engine : {e}")
        return None

def create_styled_wallpaper(raw_image_data: bytearray, output_path: str, style: str = "auto", width: int = 1920, height: int = 1080) -> bool:
    """Version statique pour changer le fond d'écran Windows classique via app.pyw."""
    try:
        with Image.open(io.BytesIO(raw_image_data)) as img:
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            bg_base = img.resize((width, height), Image.Resampling.LANCZOS)
            bg = bg_base.filter(ImageFilter.GaussianBlur(radius=75))
            bg = ImageEnhance.Brightness(bg).enhance(0.4)
            
            cover_size = int(height * 0.48)
            cover = prepare_cover_hd_sim(img, cover_size)
            cover = ImageOps.expand(cover, border=4, fill='white')
            refl = add_reflection(cover)
            
            # Montage final
            obj = Image.new("RGBA", (cover.width, cover.height + refl.height), (0, 0, 0, 0))
            obj.paste(cover.convert("RGBA"), (0, 0))
            obj.paste(refl, (0, cover.height))
            
            final_bg = bg.convert("RGBA")
            final_bg.paste(obj, ((width - obj.width) // 2, (height - obj.height) // 2), obj)
            final_bg.convert("RGB").save(output_path, "JPEG", quality=90)
            return True
    except Exception as e:
        print(f"[ImageProcessor] Erreur Statique : {e}")
        return False

def prepare_cover_hd_sim(img, size):
    """Algorithme de Super-Résolution simulée pour éviter la pixellisation."""
    temp_size = int(size * 1.2)
    cover = img.resize((temp_size, temp_size), Image.Resampling.LANCZOS)
    cover = cover.filter(ImageFilter.SMOOTH_MORE)
    cover = cover.resize((size, size), Image.Resampling.LANCZOS)
    
    # Ajout d'un grain très fin pour masquer les artefacts
    img_array = np.array(cover).astype(np.float32)
    noise = np.random.normal(0, 7, img_array.shape)
    img_array = np.clip(img_array + noise, 0, 255).astype(np.uint8)
    cover = Image.fromarray(img_array)
    
    cover = ImageEnhance.Contrast(cover).enhance(1.1)
    cover = cover.filter(ImageFilter.UnsharpMask(radius=1.0, percent=150, threshold=2))
    return cover

def add_reflection(cover, opacity=0.3, height_ratio=0.3):
    """Génère le reflet miroir dégradé."""
    w, h = cover.size
    refl_h = int(h * height_ratio)
    reflection = cover.crop((0, h - refl_h, w, h))
    reflection = ImageOps.flip(reflection)
    
    gradient = Image.new("L", (1, refl_h))
    for y in range(refl_h):
        gradient.putpixel((0, y), int(255 * (1 - y / refl_h)))
    
    gradient = gradient.resize((w, refl_h))
    reflection = reflection.convert("RGBA")
    reflection.putalpha(gradient.point(lambda p: int(p * opacity)))
    return reflection