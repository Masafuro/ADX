# Copy this file to "bridge.config.local.ps1" in the same folder and edit values.
# "bridge.config.local.ps1" is git-ignored so tokens and hostnames are never committed.

# Ubuntu / LXD SSH target:
# - If using an entry from ~/.ssh/config (e.g. "AG-G3" already configured for EasyEDA),
#   set $UBUNTU_HOST = "AG-G3" and leave $UBUNTU_USER, $SSH_PORT, $SSH_KEY empty.
$UBUNTU_USER = ""
$UBUNTU_HOST = "AG-G3"
$SSH_PORT    = ""
$SSH_KEY     = ""

# Port used on both Windows (127.0.0.1) and Ubuntu (127.0.0.1) via SSH reverse tunnel.
# EasyEDA uses 3030, so build123d defaults to 3031 to allow simultaneous use.
$MCP_PORT    = 3031

# WSL2 distribution name where native Linux Docker Engine (/usr/bin/docker) is installed
$WSL_DISTRO  = "Ubuntu"

# Container resource limits
$DOCKER_CPUS   = "4"
$DOCKER_MEMORY = "4g"

# Set to $true to run `wsl --terminate $WSL_DISTRO` on exit (frees all WSL2 RAM).
# Set to $false if you keep other work open in that WSL2 distro.
$TERMINATE_WSL_ON_EXIT = $false

# Bearer token for build123d HTTP MCP auth (must match ~/.config/build123d-bridge/token on Ubuntu).
# Generate a random token in PowerShell with:
#   -join ((1..32) | ForEach-Object { '{0:x}' -f (Get-Random -Maximum 16) })
$MCP_TOKEN   = "REPLACE_WITH_RANDOM_TOKEN"
