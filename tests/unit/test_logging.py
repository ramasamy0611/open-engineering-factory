import json
import logging
from io import StringIO
from pathlib import Path

from oef.logging import JsonFormatter, configure_logging, get_logger


def _records(stream: StringIO) -> list[dict]:
    return [json.loads(line) for line in stream.getvalue().splitlines() if line]


def test_configure_logging_writes_json_with_extra_fields():
    stream = StringIO()
    configure_logging("INFO", stream=stream)

    get_logger("doctor").info("diagnostics complete", extra={"passed": 5})

    [entry] = _records(stream)
    assert entry["level"] == "INFO"
    assert entry["logger"] == "oef.doctor"
    assert entry["message"] == "diagnostics complete"
    assert entry["passed"] == 5
    assert "timestamp" in entry
    assert "pathname" not in entry
    assert "lineno" not in entry
    assert "args" not in entry


def test_configure_logging_filters_by_level():
    stream = StringIO()
    configure_logging("WARNING", stream=stream)
    logger = get_logger("test")

    logger.debug("ignored")
    logger.info("also ignored")
    logger.warning("kept")

    [entry] = _records(stream)
    assert entry["message"] == "kept"
    assert entry["level"] == "WARNING"


def test_get_logger_uses_oef_namespace():
    assert get_logger("oef").name == "oef"
    assert get_logger("oef.cli").name == "oef.cli"
    assert get_logger("doctor").name == "oef.doctor"


def test_logging_includes_exception_and_serializes_values():
    stream = StringIO()
    configure_logging("INFO", stream=stream)
    logger = get_logger("test")

    try:
        raise ValueError("boom")
    except ValueError:
        logger.exception("failed", extra={"path": Path("/tmp/example")})

    [entry] = _records(stream)
    assert entry["message"] == "failed"
    assert entry["path"] == "/tmp/example"
    assert "ValueError: boom" in entry["exception"]


def test_json_formatter_omits_standard_fields():
    record = logging.LogRecord(
        name="oef.example",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="hello",
        args=(),
        exc_info=None,
    )
    payload = json.loads(JsonFormatter().format(record))

    assert payload["message"] == "hello"
    assert "filename" not in payload
    assert "process" not in payload
