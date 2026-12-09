# Source this file before running anything in the project:
#   . /root/trp/platform/env.sh
#
# It puts the project-local tools on PATH and points every tool's state at
# directories inside /root/trp/.tools, so nothing on this machine is changed
# outside the project.
export TRP_ROOT=/root/trp

# uv and the managed CPython it downloads (Harbor needs Python >= 3.12; the
# system Python is 3.8).
export UV_PYTHON_INSTALL_DIR="$TRP_ROOT/.tools/python"
export UV_CACHE_DIR="$TRP_ROOT/.tools/uv-cache"
export UV_TOOL_DIR="$TRP_ROOT/.tools/uv-tools"
export UV_TOOL_BIN_DIR="$TRP_ROOT/.tools/bin"

export PATH="$TRP_ROOT/.tools/venv/bin:$TRP_ROOT/.tools/uv:$PATH"
