"""WebP output provider."""

from itertools import chain
from typing import Iterator

from PIL import Image

from .base import PillowSequenceOutputProvider

METHOD = 4
QUALITY = 100


class WebPOutputProvider(PillowSequenceOutputProvider):
    """Output provider for WebP format."""

    @property
    def output_format(self) -> str:
        return "webp"

    @property
    def save_options(self) -> dict[str, object]:
        return {
            "lossless": True,
            "quality": QUALITY,
            "method": METHOD,
        }

    def encode(self, frames: Iterator[Image.Image], frame_duration: int) -> bytes:
        """
        Encode each frame as it arrives, so long animations need little memory.

        Pillow's own ``save`` first collects all frames, hundreds of megabytes for
        a whole game. This calls Pillow's encoder the same way, with the same result.
        """
        first = next(frames, None)
        second = next(frames, None)
        if first is None or second is None:
            return super().encode(iter([first] if first else []), frame_duration)

        frames = chain((first, second), frames)
        # Size, background, loop, minimize size, key frame distances, mixed, verbose.
        settings = (first.size, 0, 0, False, 9, 17, False, False)
        try:
            # Pillow can lack WebP support, which must not affect other formats.
            from PIL import _webp

            encoder = _webp.WebPAnimEncoder(*settings)
        except (ImportError, TypeError):
            # Pillow explains missing support itself. Other versions of it may
            # order the settings differently.
            return super().encode(frames, frame_duration)

        time = 0
        for frame in frames:
            encoder.add(frame.getim(), time, True, QUALITY, 100, METHOD)
            time += frame_duration
        encoder.add(None, time, True, QUALITY, 100, 0)
        return encoder.assemble("", "", "")
