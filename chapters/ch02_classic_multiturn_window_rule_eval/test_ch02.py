"""Tests for ch02_classic_multiturn_window_rule_eval."""

from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).parent


def _load(filename: str):
    import sys
    mod_name = f"{HERE.name}_{filename.replace(".py", "")}"
    spec = importlib.util.spec_from_file_location(mod_name, HERE / filename)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_beginner_window_preserves_system_and_drops_old_turn():
    mod = _load("01_beginner.py")
    res = mod.run_beginner()
    assert isinstance(res, dict)
    assert res["system_preserved"] is True
    assert res["windowed_messages"] == 5  # 1 system + 2 turns * 2
    assert res["allergy_in_window"] is False
    assert res["rule_eval"]["passed"] is True


def test_expert_larger_window_retains_constraints():
    mod = _load("02_expert.py")
    res = mod.run_expert()
    assert isinstance(res, dict)
    assert res["full_window_score"] > res["small_window_score"]
    assert res["small_window_passed"] is False
    assert res["full_window_passed"] is True
    assert Path(res["output_path"]).name == "ch02_multiturn_eval.json"
    assert Path(res["output_path"]).exists()
