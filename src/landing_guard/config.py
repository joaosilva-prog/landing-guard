"""Leitura e validação do datasets.toml."""

from dataclasses import fields
import re
import tomllib
from pathlib import Path
from landing_guard.models import Settings, DatasetConfig, AppConfig

SUPPORTED_FORMATS = ("csv", "json")

class ConfigError(Exception):
    """Configuração inválida ou ilegível."""
    pass

def _parse_settings(raw: dict) -> Settings:
    fds = [fd.name for fd in fields(Settings)]
    for key in raw:
        if key in fds:
            continue
        else:
            raise ConfigError(f"chave não reconhecida: {key}.")
    
    settings = Settings(**raw)

    return settings

def _parse_dataset(name: str, raw: dict) -> DatasetConfig:
    miss = [key for key in ("pattern", "format") if key not in raw]
    if miss:
        raise ConfigError(f"dataset '{name}': campo obrigatório ausente: {miss}.")
    elif raw["format"] not in SUPPORTED_FORMATS:
        raise ConfigError(f"dataset '{name}': format '{raw['format']}' não suportado (use {SUPPORTED_FORMATS}).")
    
    try:
        r = re.compile(raw["pattern"])
    except re.error as e:
            raise ConfigError(f"dataset '{name}': regex inválida: {e.msg}") from e
        
    if not "dt" in r.groupindex:
        raise ConfigError(f"dataset '{name}': a regex precisa do grupo nomeado (?P<dt>...).")
    elif not raw.get("required_columns", []) if raw["format"] == "csv" else not raw.get("required_keys", []):
        raise ConfigError(f"required_columns ou required_keys faltantes no dataset: '{name}'.")
    else:
        required = tuple(raw["required_columns"]) if raw["format"] == "csv" else tuple(raw["required_keys"])
        return DatasetConfig(name, r, raw["format"], required)

def load_config(path: Path) -> AppConfig:
    if not path.exists():
        raise ConfigError("arquivo de configuração não encontrado: datasets.toml")
    
    try:
        with open(path, 'rb') as file:
            toml = tomllib.load(file)
    except tomllib.TOMLDecodeError as e:
            raise ConfigError(f"{path} inválido: {str(e)}")
        
    
    settings = _parse_settings(toml.get("settings", {}))
    datasets = {}
    for name, item in toml.get("datasets", {}).items():
        datasets[name] = _parse_dataset(name, item)
            
    if not datasets:
        raise ConfigError("nenhum dataset definido em [datasets].")
            
    return AppConfig(settings, datasets)