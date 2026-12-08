"""Estruturas de dados do landing-guard."""

from dataclasses import dataclass
from pathlib import Path
from datetime import datetime, date
import re
from enum import Enum

@dataclass(frozen=True)
class Settings:
    quarantine_dir: str = "_quarantine"
    state_file: str = "_state/processed.json"
    manifest_dir: str = "_manifests"

@dataclass(frozen=True)
class DatasetConfig:
    name: str
    pattern: re.Pattern
    format: str
    required_fields: tuple = tuple()

@dataclass(frozen=True)
class AppConfig:
    settings: Settings
    datasets: dict[str, DatasetConfig]

@dataclass(frozen=True)
class DiscoveredFile:
    path: Path
    relative_path: Path
    size_bytes: int
    modified_at: datetime
    
class FileStatus(Enum):
    OK = "ok"
    QUARANTINE = "quarantine"
    DUPLICATE = "duplicate"
    ERROR = "error"
    
@dataclass(frozen=True)
class ValidationResult:
    file: DiscoveredFile
    status: FileStatus
    dataset: str | None = None
    partition_date: date | None = None
    reason: str | None = None
    sha256: str | None = None
    destination: Path | None = None