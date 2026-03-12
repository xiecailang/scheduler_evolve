"""
Scheduler Evolve: VLLM scheduler optimization using OpenEvolve.

This package provides integration between OpenEvolve optimization framework
and VLLM inference engine for scheduler optimization.
"""

__version__ = "0.1.0"

# 添加 deps 路径，方便导入 openevolve 和 vllm
import sys
import os

_DEPS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "deps")

# 将 openevolve 和 vllm 添加到 Python 路径
_OPENVOLVE_PATH = os.path.join(_DEPS_DIR, "openevolve")
_VLLM_PATH = os.path.join(_DEPS_DIR, "vllm")

if os.path.exists(_OPENVOLVE_PATH) and _OPENVOLVE_PATH not in sys.path:
    sys.path.insert(0, _OPENVOLVE_PATH)

if os.path.exists(_VLLM_PATH) and _VLLM_PATH not in sys.path:
    sys.path.insert(0, _VLLM_PATH)
