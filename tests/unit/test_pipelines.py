"""Tests for pipeline orchestration."""

from oef.pipelines.pipeline import (
    Pipeline,
    PipelineError,
    PipelineResult,
    PipelineRunner,
)


def test_pipeline_step_creation():
    pipeline = Pipeline(name="test")
    s = pipeline.add_step("step1", lambda: "result")
    assert s.name == "step1"
    assert s.inputs == []
    assert s.description == ""


def test_pipeline_add_multiple_steps():
    pipeline = Pipeline(name="test")
    pipeline.add_step("a", lambda: 1)
    pipeline.add_step("b", lambda: 2, inputs=["a"])
    assert len(pipeline.steps) == 2


def test_pipeline_get_step():
    pipeline = Pipeline(name="test")
    pipeline.add_step("a", lambda: 1)
    step = pipeline.get_step("a")
    assert step.name == "a"


def test_pipeline_get_step_unknown_raises():
    pipeline = Pipeline(name="test")
    try:
        pipeline.get_step("unknown")
    except PipelineError as exc:
        assert "Unknown step" in str(exc)
    else:
        raise AssertionError("Expected PipelineError")


def test_pipeline_execution_order_simple():
    pipeline = Pipeline(name="test")
    pipeline.add_step("a", lambda: 1)
    pipeline.add_step("b", lambda: 2, inputs=["a"])
    pipeline.add_step("c", lambda: 3, inputs=["b"])
    order = pipeline.execution_order()
    assert order == ["a", "b", "c"]


def test_pipeline_execution_order_parallel():
    pipeline = Pipeline(name="test")
    pipeline.add_step("a", lambda: 1)
    pipeline.add_step("b", lambda: 2)
    pipeline.add_step("c", lambda: 3, inputs=["a", "b"])
    order = pipeline.execution_order()
    assert order.index("a") < order.index("c")
    assert order.index("b") < order.index("c")
    assert "c" in order


def test_pipeline_circular_dependency_raises():
    pipeline = Pipeline(name="test")
    pipeline.add_step("a", lambda: 1, inputs=["b"])
    pipeline.add_step("b", lambda: 2, inputs=["a"])
    try:
        pipeline.execution_order()
    except PipelineError as exc:
        assert "Circular dependency" in str(exc)
    else:
        raise AssertionError("Expected PipelineError")


def test_pipeline_unknown_dependency_raises():
    pipeline = Pipeline(name="test")
    pipeline.add_step("a", lambda: 1, inputs=["missing"])
    try:
        pipeline.execution_order()
    except PipelineError as exc:
        assert "Unknown dependency" in str(exc)
    else:
        raise AssertionError("Expected PipelineError")


def test_pipeline_runner_success():
    pipeline = Pipeline(name="test")
    pipeline.add_step("a", lambda: 10)
    pipeline.add_step("b", lambda a: a + 5, inputs=["a"])

    runner = PipelineRunner()
    result = runner.run(pipeline)
    assert result.success is True
    assert result.outputs["a"] == 10
    assert result.outputs["b"] == 15
    assert result.steps_completed == 2
    assert result.steps_total == 2


def test_pipeline_runner_with_initial_inputs():
    pipeline = Pipeline(name="test")
    pipeline.add_step("double", lambda x: x * 2, inputs=["x"])

    runner = PipelineRunner()
    result = runner.run(pipeline, initial_inputs={"x": 5})
    assert result.success is True
    assert result.outputs["double"] == 10


def test_pipeline_runner_step_failure():
    def boom():
        raise ValueError("crash")

    pipeline = Pipeline(name="test")
    pipeline.add_step("a", boom)

    runner = PipelineRunner()
    result = runner.run(pipeline)
    assert result.success is False
    assert len(result.errors) == 1
    assert "crash" in result.errors[0]
    assert result.steps_completed == 0


def test_pipeline_result_creation():
    result = PipelineResult(
        success=True, outputs={"a": 1}, steps_completed=1, steps_total=1
    )
    assert result.success is True
    assert result.outputs == {"a": 1}
    assert result.errors == []
    assert result.steps_completed == 1
    assert result.steps_total == 1
