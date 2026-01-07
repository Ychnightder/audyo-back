import asyncio
import io
import os
from PIL import Image
from winsdk.windows.media.control import \
    GlobalSystemMediaTransportControlsSessionManager as SessionManager
from winsdk.windows.storage.streams import DataReader

async def debug_media_image():
    """
    Récupère l'image brute de Windows et affiche ses propriétés réelles.
    """
    print("--- Diagnostic de l'image source ---")
    
    try:
        # 1. Connexion aux contrôles média de Windows
        sessions = await SessionManager.request_async()
        session = sessions.get_current_session()
        
        if not session:
            print("Erreur : Aucune musique n'est en cours de lecture.")
            return

        # 2. Récupération des propriétés
        props = await session.try_get_media_properties_async()
        if not props or not props.thumbnail:
            print(f"Session trouvée ({props.title if props else 'Inconnu'}), mais aucune miniature n'est fournie.")
            return

        print(f"Musique détectée : {props.title} - {props.artist}")

        # 3. Extraction du flux binaire de l'image
        stream = await props.thumbnail.open_read_async()
        reader = DataReader(stream.get_input_stream_at(0))
        await reader.load_async(stream.size)
        buffer = reader.read_buffer(stream.size)
        
        # 4. Conversion en objet Image (Pillow) pour analyse
        image_bytes = bytearray(buffer)
        with Image.open(io.BytesIO(image_bytes)) as img:
            width, height = img.size
            format_type = img.format
            
            print(f"\nRESULTATS :")
            print(f"- Résolution originale : {width}x{height} pixels")
            print(f"- Format du fichier : {format_type}")
            print(f"- Mode de couleur : {img.mode}")
            
            # 5. Sauvegarde brute
            filename = "original_debug_capture.png"
            img.save(filename)
            print(f"\nLe fichier original a été sauvegardé sous : {os.path.abspath(filename)}")
            
            if width < 600:
                print("\nCONSTAT : L'image est petite (basse résolution).")
                print("C'est pourquoi elle paraît pixelisée une fois étirée en fond d'écran.")
            else:
                print("\nCONSTAT : L'image a une bonne résolution.")

    except Exception as e:
        print(f"Erreur lors du test : {e}")

if __name__ == "__main__":
    # Lancement du test
    asyncio.run(debug_media_image())