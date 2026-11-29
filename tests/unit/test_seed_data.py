"""Guard the default playbook against drifting from the dashboard demo data."""

import re
from pathlib import Path

from app.models.enums import UserStage
from app.seed_data import DEFAULT_PLAYBOOK_STEPS

_DASHBOARD_HTML = (
    Path(__file__).resolve().parents[2] / "app" / "static" / "dashboard.html"
)
_DEMO_STEP = re.compile(
    r'step\("(?P<stage>[a-z_]+)", "(?P<title>[^"]+)", (?P<due>\d+)\)'
)


def test_default_playbook_has_one_first_step_per_stage() -> None:
    first_steps = [step for step in DEFAULT_PLAYBOOK_STEPS if step.position == 1]
    assert {step.stage for step in first_steps} == {
        UserStage.ACTIVATED,
        UserStage.FIRST_USE,
        UserStage.ACTIVE,
    }
    assert len(first_steps) == len({step.stage for step in first_steps})


def test_dashboard_demo_steps_match_default_playbook() -> None:
    seeded = {
        (step.stage.value, step.title, step.due_within_days)
        for step in DEFAULT_PLAYBOOK_STEPS
        if step.position == 1
    }
    demo = {
        (match["stage"], match["title"], int(match["due"]))
        for match in _DEMO_STEP.finditer(_DASHBOARD_HTML.read_text(encoding="utf-8"))
    }
    assert demo, "dashboard demo data no longer uses step(...); update this test"
    assert demo <= seeded
