# Configuration

OEF uses typed, validated settings with clear precedence:

```
defaults  <  oef.toml  <  OEF_* environment variables  <  CLI flags
```

Invalid values fail fast with a readable error and exit code `2`.

## Configuration file

Settings live in `oef.toml`:

```toml
[logging]
level = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

The file is resolved in this order:

1. `--config PATH` CLI flag.
2. `OEF_CONFIG_FILE` environment variable.
3. `oef.toml` found in the current directory or any parent directory.

Unknown keys and invalid values are rejected.

## Environment variables

Use the `OEF_` prefix and `__` to separate nested sections:

```bash
export OEF_LOGGING__LEVEL=DEBUG
```

## CLI overrides

```bash
uv run oef --log-level DEBUG config
uv run oef --config path/to/oef.toml config
```

## Inspecting effective settings

```bash
uv run oef config
```

Prints the fully resolved configuration as JSON, including file, environment,
and CLI overrides.
