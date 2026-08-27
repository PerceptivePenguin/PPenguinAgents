"""Acceptance smoke tests for PPenguin package exports and offline wiring."""

from types import SimpleNamespace

from ppenguin import (
    Config,
    PPenguinLLM,
    PlanAndSolveAgent,
    PlanSolveAgent,
    ReActAgent,
    ReflectionAgent,
    SimpleAgent,
    ToolRegistry,
)


class DummyLLM:
    """Offline LLM stub for acceptance smoke tests."""

    def __init__(self):
        self.model = "dummy-model"
        self.provider = "dummy"
        self.temperature = 0.0
        self.max_tokens = 128

    def invoke(self, messages, **kwargs):
        return SimpleNamespace(content="dummy response", usage={}, latency_ms=0)


def _offline_config() -> Config:
    return Config(
        trace_enabled=False,
        skills_enabled=False,
        subagent_enabled=False,
        todowrite_enabled=False,
        devlog_enabled=False,
        session_enabled=False,
    )


def test_public_exports_are_available():
    assert PPenguinLLM is not None
    assert ToolRegistry is not None
    assert SimpleAgent is not None
    assert ReActAgent is not None
    assert ReflectionAgent is not None
    assert PlanSolveAgent is not None


def test_plan_and_solve_alias():
    assert PlanAndSolveAgent is PlanSolveAgent


def test_agents_can_be_instantiated_offline():
    llm = DummyLLM()
    config = _offline_config()

    simple_agent = SimpleAgent(name="simple", llm=llm, config=config, enable_tool_calling=False)
    react_agent = ReActAgent(name="react", llm=llm, config=config, tool_registry=ToolRegistry(), max_steps=1)
    reflection_agent = ReflectionAgent(name="reflection", llm=llm, config=config, max_iterations=1)
    plan_agent = PlanAndSolveAgent(name="plan", llm=llm, config=config)

    assert simple_agent.name == "simple"
    assert react_agent.name == "react"
    assert reflection_agent.name == "reflection"
    assert plan_agent.name == "plan"


def test_simple_agent_offline_run_returns_text():
    llm = DummyLLM()
    config = _offline_config()
    agent = SimpleAgent(name="simple", llm=llm, config=config, enable_tool_calling=False)

    result = agent.run("hello")
    assert isinstance(result, str)
    assert result == "dummy response"
