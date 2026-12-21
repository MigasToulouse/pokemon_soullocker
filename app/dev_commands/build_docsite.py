"""build_docsite: builds the website of the documentation with MkDocs, in doc/doc_site/site.
Its settings are in doc/doc_site/mkdocs.yml, and documentation.html opens it."""
from __future__ import annotations

import os
import subprocess
import sys

from ..core.files import rel
from ..core.settings import DOC_SITE


def run() -> None:
    if not os.path.isfile(os.path.join(DOC_SITE, "mkdocs.yml")):
        sys.exit(f"Can't find {rel(DOC_SITE)}. It comes with the program: restore it from the repository.")
    print("Building the website of the documentation...", flush=True)
    # the variable hides the theme's notice about its successor
    result = subprocess.run([sys.executable, "-m", "mkdocs", "build"], cwd=DOC_SITE,
                            env={**os.environ, "NO_MKDOCS_2_WARNING": "1"})
    if result.returncode:
        sys.exit("\nERROR: couldn't build the website. Check the messages above.")
    print("\nDone. Open documentation.html to read it.")
