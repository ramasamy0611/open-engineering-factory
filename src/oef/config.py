"""Typed, layered configuration for OEF.

Precedence (lowest to highest): defaults, ``oef.toml``, environment variables
(``OEF_*``), explicit CLI overrides.
"""

from __future__ import annotations

import os
import tomllib
from collections.abc import Mapping
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

ENV_PREFIX = "OEF_"
ENV_NESTED_DELIMITER = "__"
CONFIG_ENV_VAR = "OEF_CONFIG_FILE"
CONFIG_FILENAME = "oef.toml"

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class ConfigError(Exception):
    """Raised when configuration cannot be loaded or validated."""


class LoggingConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    level: LogLevel = "INFO"

    @field_validator("level", mode="before")
    @classmethod
    def _normalize_level(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip().upper()
        return value


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    logging: LoggingConfig = Field(default_factory=LoggingConfig)


def _deep_merge(base: dict[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, Mapping) and isinstance(merged.get(key), Mapping):
            merged[key] = _deep_merge(dict(merged[key]), value)
        else:
            merged[key] = value
    return merged


def _read_toml(path: Path) -> dict[str, Any]:
    try:
        with path.open("rb") as handle:
            data = tomllib.load(handle)
    except FileNotFoundError as exc:
        raise ConfigError(f"Configuration file not found: {path}") from exc
    except OSError as exc:
        raise ConfigError(f"Could not read configuration file {path}: {exc}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"Invalid TOML in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"Configuration file {path} must contain a TOML table")
    return data


def find_config_file(start: Path | None = None) -> Path | None:
    """Search ``start`` and its parents for an ``oef.toml`` file."""
    current = (start or Path.cwd()).resolve()
    for directory in (current, *current.parents):
        candidate = directory / CONFIG_FILENAME
        if candidate.is_file():
            return candidate
    return None


def _env_to_nested(env: Mapping[str, str]) -> dict[str, Any]:
    nested: dict[str, Any] = {}
    for key, value in env.items():
        if not key.startswith(ENV_PREFIX) or key == CONFIG_ENV_VAR:
            continue
        suffix = key[len(ENV_PREFIX) :]
        if not suffix:
            continue
        parts = suffix.lower().split(ENV_NESTED_DELIMITER)
        target = nested
        for part in parts[:-1]:
            existing = target.get(part)
            if not isinstance(existing, dict):
                existing = {}
                target[part] = existing
            target = existing
        target[parts[-1]] = value
    return nested


def load_settings(
    config_file: str | Path | None = None,
    *,
    env: Mapping[str, str] | None = None,
    overrides: Mapping[str, Any] | None = None,
    cwd: Path | None = None,
) -> Settings:
    """Load and validate settings from files, environment, and overrides."""
    env_map = os.environ if env is None else env
    layers: dict[str, Any] = {}

    if config_file is not None:
        layers = _deep_merge(layers, _read_toml(Path(config_file)))
    else:
        env_path = env_map.get(CONFIG_ENV_VAR)
        if env_path:
            layers = _deep_merge(layers, _read_toml(Path(env_path)))
        else:
            discovered = find_config_file(cwd)
            if discovered is not None:
                layers = _deep_merge(layers, _read_toml(discovered))

    layers = _deep_merge(layers, _env_to_nested(env_map))
    if overrides:
        layers = _deep_merge(layers, overrides)

    try:
        return Settings.model_validate(layers)
    except ValidationError as exc:
        raise ConfigError(f"Invalid configuration:\n{exc}") from exc
