"""Compatibility bootstrap loader for the local MONTRIX platform package."""

from __future__ import annotations

import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import ModuleType


def _install_local_platform_package(root: Path) -> None:
    package_root = root / 'platform'
    spec = spec_from_file_location(
        'platform',
        package_root / '__init__.py',
        submodule_search_locations=[str(package_root)],
    )
    if spec is None or spec.loader is None:
        raise RuntimeError('Не удалось подготовить локальный пакет platform')
    module = module_from_spec(spec)
    sys.modules['platform'] = module
    spec.loader.exec_module(module)


def _load_local_bootstrap_module() -> ModuleType:
    root = Path(__file__).resolve().parent
    _install_local_platform_package(root)
    module_path = root / 'platform' / 'bootstrap' / 'bootstrap.py'
    spec = spec_from_file_location('platform.bootstrap.bootstrap', module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError('Не удалось загрузить MONTRIX bootstrap module')
    module = module_from_spec(spec)
    sys.modules['platform.bootstrap.bootstrap'] = module
    spec.loader.exec_module(module)
    return module


_BOOTSTRAP_MODULE = _load_local_bootstrap_module()
wire = _BOOTSTRAP_MODULE.wire
AppContainer = _BOOTSTRAP_MODULE.AppContainer