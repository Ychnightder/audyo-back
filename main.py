# import asyncio
# import ctypes
# import io
# import os
# import threading
# import time
# from pathlib import Path

# # Bibliothèques requises :
# # pip install winsdk pystray Pillow
# from PIL import Image, ImageFilter, ImageEnhance
# from pystray import Icon, Menu, MenuItem
# from winsdk.windows.media.control import \
#     GlobalSystemMediaTransportControlsSessionManager as SessionManager
# from winsdk.windows.storage.streams import DataReader

# class MusicWallpaperApp:
#     def __init__(self):
#         self.current_track_id = ""
#         self.is_running = True
#         self.temp_wallpaper_path = str(Path.home() / "music_wallpaper_temp.jpg")
#         self.update_interval = 2  # secondes
        
#         # Outils pour la synchronisation et le cycle de vie
#         self.loop = None
#         self.thread = None
#         self.force_update_event = None

#         # Création de l'icône de la zone de notification (System Tray)
#         self.icon = Icon("MusicWallpaper", 
#                         icon=self._create_tray_icon(),
#                         menu=Menu(
#                             MenuItem("Actualiser maintenant", self.update_wallpaper_manual),
#                             MenuItem("Quitter", self.stop_app)
#                         ))

#     def _create_tray_icon(self):
#         """Crée une icône simple pour le tray si aucune n'est fournie."""
#         img = Image.new('RGB', (64, 64), color=(73, 109, 137))
#         # On pourrait dessiner un petit logo de note de musique ici
#         return img

#     async def get_media_info(self):
#         """Récupère les informations de la musique en cours via l'API Windows."""
#         try:
#             sessions = await SessionManager.request_async()
#             current_session = sessions.get_current_session()
            
#             if not current_session:
#                 return None

#             info = await current_session.try_get_media_properties_async()
#             # Si aucune info ou pas de titre, on ignore
#             if not info or not info.title:
#                 return None

#             # Création d'un ID unique basé sur le titre et l'artiste
#             track_id = f"{info.title}_{info.artist}"
            
#             if track_id == self.current_track_id:
#                 return "NO_CHANGE"

#             self.current_track_id = track_id
            
#             # Récupération de l'image de couverture
#             thumb_stream_ref = info.thumbnail
#             if thumb_stream_ref:
#                 stream = await thumb_stream_ref.open_read_async()
#                 if stream and stream.size > 0:
#                     reader = DataReader(stream.get_input_stream_at(0))
#                     await reader.load_async(stream.size)
#                     buffer = reader.read_buffer(stream.size)
#                     return {
#                         "title": info.title,
#                         "artist": info.artist,
#                         "album": info.album_title,
#                         "image_data": buffer
#                     }
#         except Exception as e:
#             print(f"Erreur lors de la récupération des métadonnées : {e}")
        
#         return None

#     def process_and_set_wallpaper(self, media_dict):
#         """Transforme la pochette en un fond d'écran stylé et l'applique."""
#         try:
#             # Convertir le buffer Windows en image PIL
#             stream = io.BytesIO(bytearray(media_dict["image_data"]))
#             img = Image.open(stream)

#             # --- EFFET VISUEL "STYLER" ---
#             width, height = 1920, 1080 # Résolution cible
            
#             background = img.resize((width, height), Image.Resampling.LANCZOS)
#             background = background.filter(ImageFilter.GaussianBlur(radius=80))
            
#             enhancer = ImageEnhance.Brightness(background)
#             background = enhancer.enhance(0.6)

#             cover_size = 600
#             thumb = img.resize((cover_size, cover_size), Image.Resampling.LANCZOS)
            
#             pos = ((width - cover_size) // 2, (height - cover_size) // 2)
#             background.paste(thumb, pos)

#             background.save(self.temp_wallpaper_path, "JPEG", quality=95)

#             ctypes.windll.user32.SystemParametersInfoW(20, 0, self.temp_wallpaper_path, 3)
#             print(f"Wallpaper mis à jour : {media_dict['title']} - {media_dict['artist']}")
#             self.icon.notify(
#                 title="Fond d'écran mis à jour",
#                 message=f"{media_dict['title']} - {media_dict['artist']}"
#             )

#         except Exception as e:
#             print(f"Erreur lors du traitement de l'image : {e}")

#     async def main_loop(self):
#         """Boucle principale de surveillance de la musique."""
#         while self.is_running:
#             try:
#                 # Attend un événement (manuel) ou le timeout (automatique)
#                 await asyncio.wait_for(self.force_update_event.wait(), timeout=self.update_interval)
#                 self.force_update_event.clear()
#                 self.current_track_id = ""  # Forcer la mise à jour
#             except asyncio.TimeoutError:
#                 pass  # Comportement normal, on continue
#             except Exception as e:
#                 print(f"Erreur dans la boucle d'attente : {e}")
#                 if self.is_running:
#                     await asyncio.sleep(self.update_interval) # Evite de boucler trop vite en cas d'erreur
#                     continue
            
#             if not self.is_running:
#                 break

#             result = await self.get_media_info()
            
#             if result and result != "NO_CHANGE":
#                 self.process_and_set_wallpaper(result)

#     def run_async_loop(self):
#         """Configure et lance la boucle asyncio dans un thread dédié."""
#         self.loop = asyncio.new_event_loop()
#         asyncio.set_event_loop(self.loop)
#         self.force_update_event = asyncio.Event()
#         self.loop.run_until_complete(self.main_loop())

#     def update_wallpaper_manual(self, icon=None, item=None):
#         """Déclenche une mise à jour manuelle depuis le thread principal."""
#         if self.loop:
#             self.loop.call_soon_threadsafe(self.force_update_event.set)

#     def stop_app(self, icon=None, item=None):
#         """Arrête l'icône, ce qui débloque le thread principal."""
#         self.icon.stop()

#     def start(self):
#         """Démarre l'application, le thread de surveillance et l'icône."""
#         self.thread = threading.Thread(target=self.run_async_loop)
#         self.thread.start()
        
#         # Bloque le thread principal jusqu'à ce que icon.stop() soit appelé
#         self.icon.run()

#         # --- Début de la séquence d'arrêt propre ---
#         self.is_running = False
        
#         # Réveille la boucle pour qu'elle puisse se terminer
#         if self.loop:
#             self.loop.call_soon_threadsafe(self.force_update_event.set)
        
#         # Attend que le thread de surveillance se termine proprement
#         if self.thread:
#             self.thread.join()

#         # Nettoyage final
#         if os.path.exists(self.temp_wallpaper_path):
#             try:
#                 os.remove(self.temp_wallpaper_path)
#                 print("Fichier temporaire supprimé.")
#             except Exception as e:
#                 print(f"Erreur lors de la suppression du fichier temporaire : {e}")

# if __name__ == "__main__":
#     app = MusicWallpaperApp()
#     app.start()