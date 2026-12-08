"""Descoberta de arquivos na landing zone."""

import logging
from datetime import datetime, timezone
from pathlib import Path
from collections.abc import Iterator
from landing_guard.models import DiscoveredFile

logger = logging.getLogger(__name__)

HIDDEN_PREFIXES = (".", )
TEMP_PREFIXES = ("~", )
TEMP_SUFFIXES = (".tmp", ".part")

def should_ignore(path: Path) -> str | None:
    if path.name.startswith(HIDDEN_PREFIXES):
        return "arquivo oculto"
    elif path.name.startswith(TEMP_PREFIXES) or path.name.endswith(TEMP_SUFFIXES):
        return "arquivo temporário"
    return None

def _to_discovered(path: Path, source: Path) -> DiscoveredFile:
    info = path.stat()
    size = info.st_size
    utc = datetime.fromtimestamp(info.st_mtime, tz=timezone.utc)
    rel = path.relative_to(source)
    return DiscoveredFile(path, rel, size, utc)

def scan(source: Path) -> Iterator[DiscoveredFile]:
    for file in sorted(source.rglob("*")):
        if not file.is_file():
            continue
        reason = should_ignore(file)
        if reason:
            logger.debug("%s: %s", reason, file)
            continue
        
        try:
            dsfile = _to_discovered(file, source)
        except OSError as e:
            logger.warning("%s: %s", e, file)
        yield dsfile