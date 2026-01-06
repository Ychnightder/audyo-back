import io
from PIL import Image, ImageFilter, ImageEnhance

def create_styled_wallpaper(raw_image_data: bytearray, output_path: str, width: int = 1920, height: int = 1080) -> bool:
    """
    Transforme une pochette brute en un fond d'écran avec effet de flou.
    """
    try:
        with Image.open(io.BytesIO(raw_image_data)) as img:
            # 1. Création de l'arrière-plan flou (étiré)
            bg = img.resize((width, height), Image.Resampling.LANCZOS)
            bg = bg.filter(ImageFilter.GaussianBlur(radius=70))
            
            # Assombrissement pour la lisibilité du bureau
            bg = ImageEnhance.Brightness(bg).enhance(0.5)

            # 2. Ajout de la pochette nette au centre
            cover_size = int(min(width, height) * 0.5) # 50% de la hauteur
            cover = img.resize((cover_size, cover_size), Image.Resampling.LANCZOS)
            
            # Calcul de la position centrale
            pos = ((width - cover_size) // 2, (height - cover_size) // 2)
            bg.paste(cover, pos)

            # 3. Sauvegarde
            bg.save(output_path, "JPEG", quality=90)
            return True
    except Exception as e:
        print(f"[Image] Erreur de traitement : {e}")
        return False