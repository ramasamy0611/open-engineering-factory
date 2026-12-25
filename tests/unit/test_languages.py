import json

import pytest

from oef.languages import MarkerAdapter, detect_languages
from oef.languages.java import JAVA_ADAPTER
from oef.languages.python import PYTHON_ADAPTER
from oef.languages.typescript import TYPESCRIPT_ADAPTER


def test_marker_adapter_returns_present_markers_in_configured_order(tmp_path):
    (tmp_path / "requirements.txt").write_text("", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    adapter = MarkerAdapter(
        name="demo",
        language="Demo",
        markers=("pyproject.toml", "requirements.txt", "setup.py"),
    )

    assert adapter.match(tmp_path) == ("pyproject.toml", "requirements.txt")


def test_python_adapter_detects_packaging_files(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")

    assert PYTHON_ADAPTER.match(tmp_path) == ("pyproject.toml",)


def test_java_adapter_detects_maven_and_gradle_files(tmp_path):
    (tmp_path / "pom.xml").write_text("", encoding="utf-8")
    (tmp_path / "build.gradle.kts").write_text("", encoding="utf-8")

    assert JAVA_ADAPTER.match(tmp_path) == ("pom.xml", "build.gradle.kts")


def test_typescript_adapter_detects_tsconfig(tmp_path):
    (tmp_path / "tsconfig.json").write_text("{}", encoding="utf-8")

    assert TYPESCRIPT_ADAPTER.match(tmp_path) == ("tsconfig.json",)


def test_typescript_adapter_detects_typescript_dependency(tmp_path):
    package = {"devDependencies": {"typescript": "^5.9.0"}}
    (tmp_path / "package.json").write_text(json.dumps(package), encoding="utf-8")

    assert TYPESCRIPT_ADAPTER.match(tmp_path) == ("package.json",)


def test_typescript_adapter_reports_both_markers(tmp_path):
    package = {"dependencies": {"typescript": "^5.9.0"}}
    (tmp_path / "package.json").write_text(json.dumps(package), encoding="utf-8")
    (tmp_path / "tsconfig.json").write_text("{}", encoding="utf-8")

    assert TYPESCRIPT_ADAPTER.match(tmp_path) == ("tsconfig.json", "package.json")


def test_typescript_adapter_ignores_plain_javascript_package(tmp_path):
    package = {"dependencies": {"react": "^19.0.0"}}
    (tmp_path / "package.json").write_text(json.dumps(package), encoding="utf-8")

    assert TYPESCRIPT_ADAPTER.match(tmp_path) == ()


def test_typescript_adapter_ignores_invalid_package_json(tmp_path):
    (tmp_path / "package.json").write_text("{not valid json", encoding="utf-8")

    assert TYPESCRIPT_ADAPTER.match(tmp_path) == ()


def test_typescript_adapter_ignores_non_object_package_json(tmp_path):
    (tmp_path / "package.json").write_text("[]", encoding="utf-8")

    assert TYPESCRIPT_ADAPTER.match(tmp_path) == ()


def test_detect_languages_finds_python_java_and_typescript(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / "pom.xml").write_text("", encoding="utf-8")
    (tmp_path / "tsconfig.json").write_text("{}", encoding="utf-8")

    detected = detect_languages(tmp_path)

    assert [
        (project.adapter, project.language, project.markers) for project in detected
    ] == [
        ("python", "Python", ("pyproject.toml",)),
        ("java", "Java", ("pom.xml",)),
        ("typescript", "TypeScript", ("tsconfig.json",)),
    ]
    assert all(project.root == tmp_path.resolve() for project in detected)


def test_detect_languages_returns_empty_list_for_unknown_project(tmp_path):
    assert detect_languages(tmp_path) == []


def test_detect_languages_accepts_injected_adapters(tmp_path):
    (tmp_path / "custom.marker").write_text("", encoding="utf-8")
    adapter = MarkerAdapter(
        name="custom",
        language="Custom",
        markers=("custom.marker",),
    )

    detected = detect_languages(tmp_path, adapters=(adapter,))

    assert [project.adapter for project in detected] == ["custom"]


def test_detect_languages_rejects_missing_directory(tmp_path):
    missing = tmp_path / "missing"

    with pytest.raises(NotADirectoryError, match="Project directory not found"):
        detect_languages(missing)


def test_java_quality_checks_skips_when_no_build_tool(tmp_path):
    from oef.languages.java import run_java_quality_checks

    results = run_java_quality_checks(tmp_path)
    assert len(results) == 1
    assert results[0].status == "skipped"
    assert "no Java build tool" in results[0].detail


def test_typescript_quality_checks_skips_when_no_npm(tmp_path, monkeypatch):
    import shutil

    monkeypatch.setattr(shutil, "which", lambda x: None)
    from oef.languages.typescript import run_typescript_quality_checks

    results = run_typescript_quality_checks(tmp_path)
    assert results[0].status == "skipped"
    assert "npm is not installed" in results[0].detail
