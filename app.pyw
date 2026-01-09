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
        self.temp_path = str(Path.home() / "music_wallpaper_current.jpg")
        
        # Configuration du Tray
        self.icon = Icon(
            "MusicWallpaper",
            icon=system_utils.create_default_tray_icon(),
            menu=Menu(
                MenuItem("Actualiser", self.force_update),
                MenuItem("Quitter", self.stop_app)
            )
        )

    async def core_loop(self):
        while self.is_running:
            data = await media_manager.fetch_current_media_data()
            if data and data["track_id"] != self.current_track_id:
                if data["image_data"]:
                    if image_processor.create_styled_wallpaper(data["image_data"], self.temp_path):
                        system_utils.apply_wallpaper(self.temp_path)
                        self.current_track_id = data["track_id"]
            await asyncio.sleep(3)

    def force_update(self): self.current_track_id = ""
    def stop_app(self, icon):
        self.is_running = False
        self.icon.stop()

    def run(self):
        thread = threading.Thread(target=lambda: asyncio.run(self.core_loop()), daemon=True)
        thread.start()
        self.icon.run()

if __name__ == "__main__":
    MusicWallpaperApp().run()


