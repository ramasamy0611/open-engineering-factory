"""Tests for agent planning."""

from oef.agents.planning import Plan, PlanStep, TaskPlanner


def test_plan_step_creation():
    step = PlanStep(index=0, description="Do something")
    assert step.index == 0
    assert step.description == "Do something"
    assert step.status == "pending"
    assert step.result is None


def test_plan_add_step():
    plan = Plan(goal="fix bug")
    step = plan.add_step("Analyse code")
    assert step.index == 0
    assert step.description == "Analyse code"
    assert len(plan.steps) == 1


def test_plan_add_multiple_steps():
    plan = Plan(goal="fix bug")
    plan.add_step("Analyse code")
    plan.add_step("Implement fix")
    assert len(plan.steps) == 2
    assert plan.steps[1].index == 1


def test_plan_mark_completed():
    plan = Plan(goal="fix bug")
    plan.add_step("Analyse code")
    plan.mark_completed(0, "done")
    assert plan.steps[0].status == "completed"
    assert plan.steps[0].result == "done"


def test_plan_mark_failed():
    plan = Plan(goal="fix bug")
    plan.add_step("Analyse code")
    plan.mark_failed(0, "error")
    assert plan.steps[0].status == "failed"
    assert plan.steps[0].result == "error"


def test_plan_is_complete():
    plan = Plan(goal="fix bug")
    plan.add_step("Step 1")
    plan.add_step("Step 2")
    assert plan.is_complete is False
    plan.mark_completed(0, "ok")
    assert plan.is_complete is False
    plan.mark_completed(1, "ok")
    assert plan.is_complete is True


def test_plan_has_failures():
    plan = Plan(goal="fix bug")
    plan.add_step("Step 1")
    assert plan.has_failures is False
    plan.mark_failed(0, "error")
    assert plan.has_failures is True


def test_task_planner_create_plan_with_steps():
    planner = TaskPlanner()
    plan = planner.create_plan("fix bug", steps=["Analyse", "Implement", "Test"])
    assert plan.goal == "fix bug"
    assert len(plan.steps) == 3
    assert plan.steps[0].description == "Analyse"
    assert plan.steps[2].description == "Test"


def test_task_planner_create_plan_no_steps():
    planner = TaskPlanner()
    plan = planner.create_plan("fix bug")
    assert plan.goal == "fix bug"
    assert plan.steps == []
    assert plan.is_complete is False
