import asyncio
from typing import Optional, Dict, Any
from winsdk.windows.media.control import \
    GlobalSystemMediaTransportControlsSessionManager as SessionManager
from winsdk.windows.storage.streams import DataReader

async def fetch_current_media_data() -> Optional[Dict[str, Any]]:
    """
    Récupère les métadonnées de la session média active (Spotify, Chrome, etc.) via l'API Windows.
    """
    try:
        sessions = await SessionManager.request_async()
        session = sessions.get_current_session()
        if not session:
            return None

        props = await session.try_get_media_properties_async()
        if not props:
            return None

        # Extraction de l'image (thumbnail) si elle existe
        image_data = None
        if props.thumbnail:
            stream = await props.thumbnail.open_read_async()
            reader = DataReader(stream.get_input_stream_at(0))
            await reader.load_async(stream.size)
            image_data = reader.read_buffer(stream.size)

        return {
            "title": props.title,
            "artist": props.artist,
            "track_id": f"{props.title} - {props.artist}",
            "image_data": image_data
        }
    except Exception as e:
        print(f"[Media Manager] Erreur : {e}")
        return None