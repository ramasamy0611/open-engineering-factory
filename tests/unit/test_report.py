from pathlib import Path

from oef.report import ReportRunner


def test_report_runs(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# hi")
    (tmp_path / "docs").mkdir()
    runner = ReportRunner()
    rep = runner.run(tmp_path)
    assert rep.overall_status in {"pass", "warn", "fail"}
    assert 0 <= rep.overall_score <= 100
    assert len(rep.aspects) == 6
    assert "design" in [a.name for a in rep.aspects]


def test_report_missing_dir(tmp_path: Path) -> None:
    import pytest

    from oef.report import ReportError

    runner = ReportRunner()
    with pytest.raises(ReportError):
        runner.run(tmp_path / "nope")


def test_report_json(tmp_path: Path) -> None:
    import json

    (tmp_path / "README.md").write_text("# hi")
    runner = ReportRunner()
    rep = runner.run(tmp_path)
    data = json.loads(runner.to_json(rep))
    assert "aspects" in data
    assert "overall_status" in data


def test_report_ai_summary_fallback(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# hi")
    runner = ReportRunner()
    rep = runner.run(tmp_path)
    assert (
        "unavailable" in rep.ai_summary().lower()
        or "failed" in rep.ai_summary().lower()
    )


def test_report_python_project(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[tool.coverage.run]\nsource = ["oef"]\n', encoding="utf-8"
    )
    (tmp_path / "src").mkdir()
    (tmp_path / "README.md").write_text("# hi")
    (tmp_path / "docs").mkdir()
    runner = ReportRunner()
    rep = runner.run(tmp_path)
    assert rep.overall_status in {"pass", "warn", "fail"}
    cq = next(a for a in rep.aspects if a.name == "code_quality")
    assert len(cq.findings) > 0
