"""Validação de nome dos arquivos da landing zone."""

from datetime import date, datetime
from landing_guard.models import DatasetConfig, DiscoveredFile, FileStatus, ValidationResult

class NameValidationError(Exception):
    """Nenhum match de datasets."""
    pass

def find_dataset(filename: str, datasets: dict[str, DatasetConfig]):
    matches = []
    for value in datasets.values():
        match = value.pattern.fullmatch(filename)
        if match:
            matches.append((value, match))

    if not matches:
        raise NameValidationError("O nome não corresponde a nenhum dataset configurado.")
    elif len(matches) > 1:
        raise NameValidationError(f"O nome corresponde a mais de um dataset: {matches[0][0].name}, {matches[1][0].name}")
    else:
        return matches[0]

def parse_partition_date(raw: str) -> date:
    try:
        dt = datetime.strptime(raw, "%Y-%m-%d").date()
    except ValueError as e:
        raise ValueError(f"data inválida no nome: {raw}") from e
    
    if dt > date.today():
        raise ValueError(f"data no futuro: {raw}")
    else:
        return dt

def validate_name(file: DiscoveredFile, datasets: dict[str, DatasetConfig]) -> ValidationResult:
    try:
        validated_name = find_dataset(file.path.name, datasets)
    except NameValidationError as e:
        return ValidationResult(
            file,
            FileStatus.QUARANTINE,
            reason=str(e)
        )
    try:
        partition_date = parse_partition_date(validated_name[1].group("dt"))
    except ValueError as e:
        return ValidationResult(
                    file,
                    FileStatus.QUARANTINE,
                    dataset=validated_name[0].name,
                    reason=str(e)
                )
        
    return ValidationResult(
                    file,
                    FileStatus.OK,
                    dataset=validated_name[0].name,
                    partition_date=partition_date
                )