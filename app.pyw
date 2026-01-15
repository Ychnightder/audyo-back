import asyncio
import threading
import os
from pathlib import Path
from pystray import Icon, Menu, MenuItem

import src.media_manager as media_manager
import src.image_processor as image_processor
import src.system_utils as system_utils


class MusicWallpaperApp:
    def __init__(self):
        self.current_track_id = ""
        self.is_running = True
        self.temp_path = str(Path.home() / "audyo_static_bg.jpg")
        
        # On garde le fond d'écran original pour pouvoir le remettre à la fermeture
        self.original_wallpaper = system_utils.get_current_wallpaper()
        
        self.icon = Icon(
            "Audyo",
            icon=system_utils.create_default_tray_icon(),
            menu=Menu(
                MenuItem("Actualiser", self.force_update),
                MenuItem("Quitter", self.stop_app)
            )
        )

    async def core_loop(self):
        """Boucle de surveillance simple qui met à jour le wallpaper Windows."""
        while self.is_running:
            try:
                data = await media_manager.fetch_current_media_data()
                
                if data and data["track_id"] != self.current_track_id:
                    print(f"Changement détecté : {data['track_id']}")
                    
                    # Tentative HD YouTube si l'ID est trouvé
                    final_raw = None
                    if "youtube_id" in data and data["youtube_id"]:
                        final_raw = image_processor.download_youtube_high_res(data["youtube_id"])
                    
                    if not final_raw and data["image_data"]:
                        final_raw = bytearray(data["image_data"])
                    
                    if final_raw:
                        if image_processor.create_styled_wallpaper(final_raw, self.temp_path):
                            system_utils.apply_wallpaper(self.temp_path)
                            self.current_track_id = data["track_id"]
                elif not data:
                    pass
            except Exception as e:
                print(f"[Loop] Erreur : {e}")
            
            await asyncio.sleep(3)

    def force_update(self, icon=None, item=None):
        self.current_track_id = ""

    def stop_app(self, icon=None, item=None):
        self.is_running = False
        # Restauration du fond d'écran d'origine avant de fermer
        if self.original_wallpaper:
            system_utils.apply_wallpaper(self.original_wallpaper)
        self.icon.stop()

    def run(self):
        thread = threading.Thread(target=lambda: asyncio.run(self.core_loop()), daemon=True)
        thread.start()
        self.icon.run()

if __name__ == "__main__":
    app = MusicWallpaperApp()
    app.run()