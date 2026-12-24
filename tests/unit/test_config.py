import json

import pytest
from typer.testing import CliRunner

from oef.cli.main import app
from oef.config import ConfigError, Settings, find_config_file, load_settings

runner = CliRunner()


def test_load_settings_uses_defaults(tmp_path):
    settings = load_settings(env={}, cwd=tmp_path)

    assert settings == Settings()
    assert settings.logging.level == "INFO"


def test_load_settings_reads_toml_file(tmp_path):
    config = tmp_path / "oef.toml"
    config.write_text('[logging]\nlevel = "debug"\n')

    settings = load_settings(config, env={})

    assert settings.logging.level == "DEBUG"


def test_find_config_file_walks_up_parents(tmp_path):
    config = tmp_path / "oef.toml"
    config.write_text('[logging]\nlevel = "WARNING"\n')
    nested = tmp_path / "a" / "b"
    nested.mkdir(parents=True)

    assert find_config_file(nested) == config.resolve()


def test_find_config_file_returns_none_when_absent(tmp_path):
    assert find_config_file(tmp_path) is None


def test_env_overrides_config_file(tmp_path):
    config = tmp_path / "oef.toml"
    config.write_text('[logging]\nlevel = "WARNING"\n')

    settings = load_settings(
        config,
        env={"OEF_LOGGING__LEVEL": "debug"},
    )

    assert settings.logging.level == "DEBUG"


def test_overrides_beat_environment(tmp_path):
    settings = load_settings(
        env={"OEF_LOGGING__LEVEL": "DEBUG"},
        overrides={"logging": {"level": "ERROR"}},
        cwd=tmp_path,
    )

    assert settings.logging.level == "ERROR"


def test_config_file_env_var_selects_file(tmp_path):
    config = tmp_path / "custom.toml"
    config.write_text('[logging]\nlevel = "ERROR"\n')

    settings = load_settings(
        env={"OEF_CONFIG_FILE": str(config)},
        cwd=tmp_path,
    )

    assert settings.logging.level == "ERROR"


def test_unrelated_environment_variables_are_ignored(tmp_path):
    settings = load_settings(
        env={"OTHER_LOGGING__LEVEL": "DEBUG"},
        cwd=tmp_path,
    )

    assert settings.logging.level == "INFO"


def test_invalid_level_raises_config_error(tmp_path):
    with pytest.raises(ConfigError, match="Invalid configuration"):
        load_settings(
            env={"OEF_LOGGING__LEVEL": "LOUD"},
            cwd=tmp_path,
        )


def test_invalid_toml_raises_config_error(tmp_path):
    config = tmp_path / "oef.toml"
    config.write_text("[logging\nlevel = 'INFO'\n")

    with pytest.raises(ConfigError, match="Invalid TOML"):
        load_settings(config, env={})


def test_missing_explicit_config_file_raises_config_error(tmp_path):
    with pytest.raises(ConfigError, match="Configuration file not found"):
        load_settings(tmp_path / "missing.toml", env={})


def test_unknown_config_key_is_rejected(tmp_path):
    config = tmp_path / "oef.toml"
    config.write_text('[logging]\nlevl = "DEBUG"\n')

    with pytest.raises(ConfigError, match="Invalid configuration"):
        load_settings(config, env={})


def test_cli_config_shows_defaults(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(app, ["config"])

    assert result.exit_code == 0
    assert json.loads(result.stdout) == {"logging": {"level": "INFO"}}


def test_cli_config_reads_file_cli_override_and_env(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    config = tmp_path / "custom.toml"
    config.write_text('[logging]\nlevel = "WARNING"\n')

    result = runner.invoke(app, ["--config", str(config), "config"])

    assert result.exit_code == 0
    assert json.loads(result.stdout)["logging"]["level"] == "WARNING"

    result = runner.invoke(
        app,
        ["--config", str(config), "config"],
        env={"OEF_LOGGING__LEVEL": "ERROR"},
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["logging"]["level"] == "ERROR"

    result = runner.invoke(
        app,
        ["--config", str(config), "--log-level", "debug", "config"],
        env={"OEF_LOGGING__LEVEL": "ERROR"},
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["logging"]["level"] == "DEBUG"


def test_cli_config_reports_invalid_settings(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    config = tmp_path / "bad.toml"
    config.write_text('[logging]\nlevel = "LOUD"\n')

    result = runner.invoke(app, ["--config", str(config), "config"])

    assert result.exit_code == 2
    assert "Configuration error" in result.output
