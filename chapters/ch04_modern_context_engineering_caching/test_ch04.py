"""Tests for ch04_modern_context_engineering_caching."""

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


def test_beginner_prefix_stability():
    mod = _load("01_beginner.py")
    res = mod.run_beginner()
    assert isinstance(res, dict)
    assert res["stable_cache_hit"] is True
    assert res["broken_key_mismatch"] is True


def test_expert_caching_savings_and_budget():
    mod = _load("02_expert.py")
    res = mod.run_expert()
    assert isinstance(res, dict)
    assert res["cache_hits"] == 4
    assert res["used_tokens"] <= res["token_budget"]
    assert "pin_policy" in res["kept_chunk_ids"]
    assert "noise_old" not in res["kept_chunk_ids"]
    assert res["cost_savings_pct"] > 50.0
    assert res["ttft_reduction_pct"] > 50.0
    assert Path(res["output_path"]).name == "ch04_prompt_cache.json"
    assert Path(res["output_path"]).exists()
