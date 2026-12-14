"""musiccli - пакет для обработки музыкальных плейлистов"""

__version__ = "1.0.0"

from musiccli.analyzers import Playlist  # noqa: E402
from musiccli.pipeline import MusicPipeline  # noqa: E402

__all__ = ["Playlist", "MusicPipeline", "__version__"]
