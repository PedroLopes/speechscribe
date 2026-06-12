"""Small faster-whisper command-line transcriber."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("speechscribe")
except PackageNotFoundError:  # pragma: no cover - used when running from source tree
    __version__ = "0.1.0"
