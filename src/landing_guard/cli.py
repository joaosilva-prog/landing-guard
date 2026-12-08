"""Interface de linha de comando do landing-guard."""

import argparse
import logging
from pathlib import Path
import os
from landing_guard.config import load_config, ConfigError
from landing_guard.scanner import scan
from landing_guard.validators import validate_name
from landing_guard.models import FileStatus

logger = logging.getLogger(__name__)

EXIT_OK = 0
EXIT_QUARANTINE = 1
EXIT_USAGE = 2

def cmd_run(args) -> int:
    logger.debug(f"argumentos: {vars(args)}")
    if args.source is None or args.target is None:
        logger.error("source e/ou target ausente(s). argumentos: %s", vars(args))
        return EXIT_USAGE
    elif not args.source.is_dir() or not args.source.exists():
        logger.error("%s está vazio ou não existe. argumentos: %s", args.source, vars(args))
        return EXIT_USAGE
    
    try:
        config = load_config(args.config)
    except ConfigError as e:
        logger.error("%s. argumentos: %s", e, vars(args))
        return EXIT_USAGE
    
    logger.debug("datasets carregados: %s", config.datasets)
    
    scanned = list(scan(args.source))
    mbs = total = 0
    for item in scanned:
        mbs += item.size_bytes
        total += 1
        
    logger.info("Encontrados %s arquivos (%.2f MB) em %s", total, mbs / (1024 ** 2), args.source)
    
    for item in scanned:
        validated_item = validate_name(item, config.datasets)
        if validated_item.status == FileStatus.OK:
            logger.info("%s → %s %s", item.relative_path, validated_item.dataset, validated_item.partition_date)
        else:
            logger.warning("%s → quarentena: %s", item.relative_path, validated_item.reason)

    return EXIT_OK

def cmd_status(args) -> int:
    logger.debug("argumentos: %s", vars(args))
    return EXIT_OK

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Valida e organiza arquivos de uma landing zone.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    subcmd_run = subparsers.add_parser("run", help="Valida e organiza a landing zone na camada Bronze.")
    subcmd_run.add_argument("--source", type=Path, default=os.getenv("LANDING_GUARD_SOURCE"), help="Pasta da landing zone a ser processada.")
    subcmd_run.add_argument("--target", type=Path,  default=os.getenv("LANDING_GUARD_TARGET"), help="Pasta raiz da camada Bronze.")
    subcmd_run.add_argument("--config", type=Path, default=Path("datasets.toml"), help="Arquivo de configuração dos Datasets.")
    subcmd_run.add_argument("--dry-run", action="store_true", default=False, help="Exibe o que seria executado sem alterar nada.")
    subcmd_run.add_argument("-v", "--verbose", action="store_true", default=False, help="Log detalhado (nível DEBUG).")
    subcmd_run.set_defaults(func=cmd_run)
    
    subcmd_status = subparsers.add_parser("status", help="Mostra o que já foi processado e a última execução.")
    subcmd_status.add_argument("--target", type=Path, default=os.getenv("LANDING_GUARD_TARGET"), help="Pasta raiz da camada Bronze.")
    subcmd_status.add_argument("-v", "--verbose", action="store_true", default=False, help="Log detalhado (nível DEBUG).")
    subcmd_status.set_defaults(func=cmd_status)
    
    return parser

def setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    setup_logging(args.verbose)
    return args.func(args)
