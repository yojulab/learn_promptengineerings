"""Tests for ch03_modern_cot_structured_outputs."""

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


def test_beginner_majority_vote():
    mod = _load("01_beginner.py")
    res = mod.run_beginner()
    assert isinstance(res, dict)
    assert res["vote"]["winner"] == 45000
    assert res["vote"]["consensus_ratio"] == 0.6
    assert res["validated"]["final_answer"] == 45000


def test_expert_self_healing_recovers_after_errors():
    mod = _load("02_expert.py")
    res = mod.run_expert()
    assert isinstance(res, dict)
    assert res["tickets_validated"] == 16
    assert res["consensus"]["best_answer"] == 45000
    assert res["healing_success"] is True
    assert res["healing_attempts"] == 3
    assert res["validated_output"]["recommended_refund_krw"] == 45000
    assert Path(res["output_path"]).name == "ch03_structured_outputs.json"
    assert Path(res["output_path"]).exists()
