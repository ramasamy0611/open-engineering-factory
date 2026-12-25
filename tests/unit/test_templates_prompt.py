"""Tests for prompt templates."""

from oef.templates.project import TemplateError
from oef.templates.prompt import PromptRegistry, PromptTemplate


def test_prompt_template_creation():
    prompt = PromptTemplate(
        name="code-review",
        description="Code review prompt",
        template="Review this code:\n{code}",
        variables=["code"],
    )
    assert prompt.name == "code-review"
    assert prompt.description == "Code review prompt"
    assert prompt.template == "Review this code:\n{code}"
    assert prompt.variables == ["code"]


def test_prompt_template_defaults():
    prompt = PromptTemplate(name="simple", description="Simple", template="Hello")
    assert prompt.variables == []


def test_prompt_template_render():
    prompt = PromptTemplate(
        name="greet",
        description="Greeting",
        template="Hello {name}, you are {role}.",
        variables=["name", "role"],
    )
    result = prompt.render(name="Alice", role="engineer")
    assert result == "Hello Alice, you are engineer."


def test_prompt_template_render_missing_variable_raises():
    prompt = PromptTemplate(
        name="greet",
        description="Greeting",
        template="Hello {name}",
        variables=["name"],
    )
    try:
        prompt.render()
    except TemplateError as exc:
        assert "Missing variables" in str(exc)
    else:
        raise AssertionError("Expected TemplateError")


def test_prompt_registry_register_and_get():
    registry = PromptRegistry()
    prompt = PromptTemplate(
        name="review", description="Review", template="Review {code}"
    )
    registry.register(prompt)
    assert registry.get("review") is prompt
    assert registry.list() == ["review"]


def test_prompt_registry_get_unknown_raises():
    registry = PromptRegistry()
    try:
        registry.get("unknown")
    except TemplateError as exc:
        assert "Unknown prompt" in str(exc)
    else:
        raise AssertionError("Expected TemplateError")


def test_prompt_registry_list_sorted():
    registry = PromptRegistry()
    registry.register(PromptTemplate(name="z", description="Z", template="z"))
    registry.register(PromptTemplate(name="a", description="A", template="a"))
    assert registry.list() == ["a", "z"]
