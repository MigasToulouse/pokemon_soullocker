"""The static images that come with the program (app/static_im). They're never downloaded."""
import os

from ..core.files import rel
from ..core.settings import STATIC


def static_image(filename):
    """Path of a static image, or None (with a warning) if it's missing."""
    path = os.path.join(STATIC, filename)
    if os.path.exists(path):
        return path
    print(f"WARNING: {rel(path)} is missing. It comes with the program: restore it from the repository.")
    return None
