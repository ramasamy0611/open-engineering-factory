"""Tests for project templates."""

from oef.templates.project import ProjectTemplate, TemplateError, TemplateRegistry


def test_project_template_creation():
    template = ProjectTemplate(
        name="python-cli",
        description="Python CLI project",
        language="python",
        files={"main.py": "print('hello')"},
        metadata={"version": "1.0"},
    )
    assert template.name == "python-cli"
    assert template.description == "Python CLI project"
    assert template.language == "python"
    assert template.files == {"main.py": "print('hello')"}
    assert template.metadata == {"version": "1.0"}


def test_project_template_defaults():
    template = ProjectTemplate(name="empty", description="Empty", language="python")
    assert template.files == {}
    assert template.metadata == {}


def test_template_registry_register_and_get():
    registry = TemplateRegistry()
    template = ProjectTemplate(name="py", description="Python", language="python")
    registry.register(template)
    assert registry.get("py") is template
    assert registry.list() == ["py"]


def test_template_registry_get_unknown_raises():
    registry = TemplateRegistry()
    try:
        registry.get("unknown")
    except TemplateError as exc:
        assert "Unknown template" in str(exc)
    else:
        raise AssertionError("Expected TemplateError")


def test_template_registry_list_sorted():
    registry = TemplateRegistry()
    registry.register(ProjectTemplate(name="z", description="Z", language="python"))
    registry.register(ProjectTemplate(name="a", description="A", language="python"))
    assert registry.list() == ["a", "z"]


def test_template_registry_render():
    registry = TemplateRegistry()
    template = ProjectTemplate(
        name="greeting",
        description="Greeting project",
        language="python",
        files={"main.py": "print('{message}')", "README.md": "# {name}"},
    )
    registry.register(template)
    rendered = registry.render(
        "greeting", variables={"message": "hello", "name": "MyApp"}
    )
    assert rendered["main.py"] == "print('hello')"
    assert rendered["README.md"] == "# MyApp"


def test_template_registry_render_missing_variable_raises():
    registry = TemplateRegistry()
    template = ProjectTemplate(
        name="greeting",
        description="Greeting",
        language="python",
        files={"main.py": "print('{message}')"},
    )
    registry.register(template)
    try:
        registry.render("greeting", variables={})
    except KeyError:
        pass
    else:
        raise AssertionError("Expected KeyError")
