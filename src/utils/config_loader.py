"""
utils/config_loader.py — YAML / JSON configuration loader with defaults.
"""
import json
import os
from pathlib import Path
from typing import Any

try:
    import yaml
    _HAS_YAML = True
except ImportError:
    _HAS_YAML = False

ROOT = Path(__file__).resolve().parents[2]


def _load_yaml(path: Path) -> dict:
    if not _HAS_YAML:
        raise ImportError("PyYAML is not installed — install it or use JSON configs.")
    with open(path) as f:
        return yaml.safe_load(f) or {}


def _load_json(path: Path) -> dict:
    with open(path) as f:
        return json.load(f)


def load_config(path: str | Path, defaults: dict | None = None) -> dict:
    """Load a YAML or JSON config file and merge with defaults."""
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path

    cfg: dict = {}
    if path.exists():
        if path.suffix in (".yaml", ".yml"):
            cfg = _load_yaml(path)
        elif path.suffix == ".json":
            cfg = _load_json(path)
        else:
            raise ValueError(f"Unsupported config format: {path.suffix}")

    result = dict(defaults or {})
    result.update(cfg)

    # Allow environment variable overrides: AGY_<UPPER_KEY>=value
    for key in list(result.keys()):
        env_key = f"AGY_{key.upper()}"
        if env_key in os.environ:
            result[key] = os.environ[env_key]

    return result


def get_model_config() -> dict:
    return load_config("config/model_config.yaml", defaults={
        "model_id": "gemma-4-12b-it-qat-w4a16-ct",
        "temperature": 0.1,
        "top_p": 0.9,
        "top_k": 40,
        "max_new_tokens": 2048,
        "mock_mode": True,       # True when no model checkpoint is available
    })


def get_agent_config() -> dict:
    return load_config("config/agent_config.yaml", defaults={
        "max_tool_calls": 50,
        "max_repair_iterations": 5,
        "max_wall_time": 300,
        "require_test_before_submit": True,
        "graph_enabled": True,
        "semantic_search_enabled": True,
        "top_k_files": 5,
    })


def get_eval_config() -> dict:
    return load_config("config/evaluation_config.yaml", defaults={
        "task_timeout": 60,
        "experiments": ["A_baseline", "B_structured", "C_graph_assisted", "D_complete_agent"],
        "max_tasks": 15,
        "results_dir": "results/metrics",
    })
