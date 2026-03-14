from __future__ import annotations

from pathlib import Path
from shutil import copy2
from typing import Iterable
import json

from src.config import Settings


DATASET_GROUPS: dict[str, str] = {
    "pais_envejecimiento.csv": "relational",
    "pais_poblacion.csv": "relational",
    "costos_turisticos_africa.json": "mongo",
    "costos_turisticos_america.json": "mongo",
    "costos_turisticos_asia.json": "mongo",
    "costos_turisticos_europa.json": "mongo",
    "paises_mundo_big_mac.json": "mongo",
}

EXCLUDED_PARTS = {
    ".git",
    ".venv",
    "__pycache__",
    "logs",
    "node_modules",
}


def _should_skip(path: Path) -> bool:
    return any(part in EXCLUDED_PARTS for part in path.parts)


def _target_dir(settings: Settings, group: str) -> Path:
    if group == "relational":
        return settings.relational_data_dir
    return settings.mongo_data_dir


def discover_file(settings: Settings, filename: str) -> Path:
    canonical_target = _target_dir(settings, DATASET_GROUPS[filename]) / filename
    if canonical_target.exists():
        return canonical_target

    candidates: list[Path] = []
    for path in settings.repo_root.rglob(filename):
        if _should_skip(path):
            continue
        if path == canonical_target:
            continue
        candidates.append(path)

    if not candidates:
        raise FileNotFoundError(f"No se encontro el dataset requerido: {filename}")

    candidates.sort(key=lambda path: (len(path.relative_to(settings.repo_root).parts), str(path)))
    return candidates[0]


def discover_required_files(settings: Settings) -> dict[str, Path]:
    return {filename: discover_file(settings, filename) for filename in DATASET_GROUPS}


def sync_required_files(settings: Settings, overwrite: bool = False) -> dict[str, Path]:
    settings.ensure_directories()
    discovered = discover_required_files(settings)
    synced: dict[str, Path] = {}

    for filename, source_path in discovered.items():
        target_dir = _target_dir(settings, DATASET_GROUPS[filename])
        target_path = target_dir / filename
        if overwrite or not target_path.exists() or source_path.resolve() != target_path.resolve():
            copy2(source_path, target_path)
        synced[filename] = target_path

    manifest_path = settings.data_dir / "dataset_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                filename: str(path.relative_to(settings.repo_root))
                for filename, path in synced.items()
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return synced


def iter_required_files(group: str | None = None) -> Iterable[str]:
    for filename, dataset_group in DATASET_GROUPS.items():
        if group is None or dataset_group == group:
            yield filename
