"""Estruturas de dados do landing-guard."""

from dataclasses import dataclass
import re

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