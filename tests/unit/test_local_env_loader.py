from __future__ import annotations

import os
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


def _load_config_service_module():
    root = Path(__file__).resolve().parents[2]
    path = root / "platform" / "config" / "service.py"
    spec = spec_from_file_location("montrix_platform_config_service_test", path)
    assert spec is not None and spec.loader is not None
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_load_local_env_sets_missing_values(tmp_path, monkeypatch) -> None:
    module = _load_config_service_module()
    env_file = tmp_path / ".env"
    env_file.write_text(
        "MONTRIX_BINANCE_READ_ONLY_RUNTIME_ENABLED=1\nMONTRIX_BINANCE_PRIMARY_SYMBOL=ETHUSDT\n",
        encoding="utf-8",
    )

    monkeypatch.delenv("MONTRIX_BINANCE_READ_ONLY_RUNTIME_ENABLED", raising=False)
    monkeypatch.delenv("MONTRIX_BINANCE_PRIMARY_SYMBOL", raising=False)

    loaded = module.load_local_env(env_file)

    assert loaded == env_file.resolve()
    assert os.environ["MONTRIX_BINANCE_READ_ONLY_RUNTIME_ENABLED"] == "1"
    assert os.environ["MONTRIX_BINANCE_PRIMARY_SYMBOL"] == "ETHUSDT"


def test_load_local_env_does_not_override_existing_values(tmp_path, monkeypatch) -> None:
    module = _load_config_service_module()
    env_file = tmp_path / ".env"
    env_file.write_text(
        "MONTRIX_BINANCE_READ_ONLY_RUNTIME_ENABLED=1\nMONTRIX_BINANCE_PRIMARY_SYMBOL=ETHUSDT\n",
        encoding="utf-8",
    )

    monkeypatch.setenv("MONTRIX_BINANCE_PRIMARY_SYMBOL", "BTCUSDT")

    loaded = module.load_local_env(env_file)

    assert loaded == env_file.resolve()
    assert os.environ["MONTRIX_BINANCE_PRIMARY_SYMBOL"] == "BTCUSDT"