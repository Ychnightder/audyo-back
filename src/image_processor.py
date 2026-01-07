import io
import random
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageOps, ImageDraw

def create_styled_wallpaper(raw_image_data: bytearray, output_path: str, style: str = "auto", width: int = 1920, height: int = 1080) -> bool:
    """
    Génère un fond d'écran premium avec traitement anti-pixel et effets de profondeur (sans ombre).
    """
    try:
        with Image.open(io.BytesIO(raw_image_data)) as img:
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            if style == "auto":
                style = random.choice(["blur_center", "grayscale_bg"])

            bg_base = img.resize((width, height), Image.Resampling.LANCZOS)
            
            if style == "grayscale_bg":
                return _style_grayscale_bg(img, bg_base, output_path, width, height)
            else:
                return _style_blur_center(img, bg_base, output_path, width, height)

    except Exception as e:
        print(f"[Image] Erreur de traitement : {e}")
        return False

def add_grain(img, magnitude=12):
    """Ajoute un grain subtil pour camoufler la pixellisation."""
    img_array = np.array(img).astype(np.float32)
    noise = np.random.normal(0, magnitude, img_array.shape)
    img_array += noise
    img_array = np.clip(img_array, 0, 255).astype(np.uint8)
    return Image.fromarray(img_array)

def add_vignette(img, strength=0.7):
    """Assombrit les coins pour focaliser sur le centre."""
    w, h = img.size
    vignette = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(vignette)
    max_radius = int(min(w, h) * strength)
    draw.ellipse((-max_radius, -max_radius, w + max_radius, h + max_radius), fill=255)
    vignette = vignette.filter(ImageFilter.GaussianBlur(250))
    img_rgba = img.convert("RGBA")
    black = Image.new("RGBA", img.size, (0, 0, 0, 255))
    return Image.composite(img_rgba, black, vignette).convert("RGB")
def prepare_cover(img, size):
    """Prépare la pochette avec un traitement anti-pixellisation."""
    cover = ImageOps.fit(img, (size, size), method=Image.Resampling.LANCZOS)
    cover = cover.filter(ImageFilter.GaussianBlur(0.4))
    cover = add_grain(cover, magnitude=10)
    cover = ImageEnhance.Contrast(cover).enhance(1.08)
    cover = ImageEnhance.Color(cover).enhance(1.05)
    return cover
def enhance_cover(cover):
    """Améliore la netteté sans artefacts."""
    return cover.filter(ImageFilter.UnsharpMask(radius=0.7, percent=140, threshold=3))
def add_reflection(cover, opacity=0.3, height_ratio=0.3):
    """Génère le reflet miroir dégradé sous la pochette."""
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

def make_premium_composite(img, size):
    """Assemble pochette et reflet (sans ombre)."""
    # 1. Traitement de la cover
    cover = prepare_cover(img, size)
    cover = enhance_cover(cover)
    cover = ImageOps.expand(cover, border=4, fill='white')
    
    # 2. Création du reflet
    reflection = add_reflection(cover)
    
    # 3. Montage final
    final_w = cover.width
    final_h = cover.height + reflection.height
    
    full_composite = Image.new("RGBA", (final_w, final_h), (0, 0, 0, 0))
    full_composite.paste(cover.convert("RGBA"), (0, 0), cover.convert("RGBA"))
    full_composite.paste(reflection, (0, cover.height), reflection)
    
    return full_composite

def _style_blur_center(img, bg, output_path, width, height):
    """Rendu final centré."""
    bg = bg.filter(ImageFilter.GaussianBlur(radius=75))
    bg = ImageEnhance.Brightness(bg).enhance(0.4)
    bg = add_vignette(bg)

    cover_size = int(height * 0.48)
    premium_obj = make_premium_composite(img, cover_size)

    pos_x = (width - premium_obj.width) // 2
    pos_y = (height - premium_obj.height) // 2
    
    final_bg = bg.convert("RGBA")
    final_bg.paste(premium_obj, (pos_x, pos_y), premium_obj)
    
    final_bg.convert("RGB").save(output_path, "JPEG", quality=80, optimize=True)
    return True

def _style_grayscale_bg(img, bg, output_path, width, height):
    """Style Noir et Blanc centré."""
    bg = bg.convert("L").convert("RGB")
    bg = bg.filter(ImageFilter.GaussianBlur(radius=110))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    bg = add_vignette(bg)

    cover_size = int(height * 0.48)
    premium_obj = make_premium_composite(img, cover_size)

    pos_x = (width - premium_obj.width) // 2
    pos_y = (height - premium_obj.height) // 2
    
    final_bg = bg.convert("RGBA")
    final_bg.paste(premium_obj, (pos_x, pos_y), premium_obj)
    
    final_bg.convert("RGB").save(output_path, "JPEG", quality=80, optimize=True)
    return True