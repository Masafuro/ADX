# On-demand (non-resident) build123d WSL2 Docker MCP + SSH Reverse Tunnel launcher
# Mirrors agent/easyeda/win/start_easyeda_bridge.ps1 conventions:
# - Uses native /usr/bin/docker inside WSL2 (never requires Docker Desktop).
# - Runs container unprivileged (cap_drop ALL, no /mnt/c mount, named volume only).
# - Keeps SSH private keys on Windows only (reuses existing Windows ssh.exe / AG-G3 config).
# - Cleans up container on Ctrl+C and verifies port closure.

param(
    [switch]$Rebuild
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$scriptDir     = Split-Path -Parent $MyInvocation.MyCommand.Path
$dockerCtxWin  = (Resolve-Path (Join-Path $scriptDir "..\docker")).Path
$configPath    = Join-Path $scriptDir "bridge.config.local.ps1"

$IMAGE_NAME     = "adx-build123d-mcp:latest"
$CONTAINER_NAME = "adx-build123d-mcp"
$VOLUME_NAME    = "adx_build123d_work"

$MCP_PORT              = 3031
$WSL_DISTRO            = "Ubuntu"
$DOCKER_CPUS           = "4"
$DOCKER_MEMORY         = "4g"
$TERMINATE_WSL_ON_EXIT = $false
$containerStarted      = $false
$wslHoldProc           = $null
$containerLogOut       = $null
$containerLogErr       = $null

function Write-Step {
    param([string]$Step, [string]$Message)
    $ts = Get-Date -Format "HH:mm:ss"
    Write-Host "[$ts] $Step $Message" -ForegroundColor Cyan
}

function Write-Ok {
    param([string]$Message)
    Write-Host "           [OK]   $Message" -ForegroundColor Green
}

function Write-WarnLine {
    param([string]$Message)
    Write-Host "           [WARN] $Message" -ForegroundColor Yellow
}

function Write-ErrLine {
    param([string]$Message)
    Write-Host "           [FAIL] $Message" -ForegroundColor Red
}

function Invoke-WslCmd {
    param([string[]]$CmdArgs)
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        $out = (& wsl @CmdArgs 2>&1 | Out-String)
        $code = $LASTEXITCODE
        return @{ ExitCode = $code; Output = $out.Trim() }
    } finally {
        $ErrorActionPreference = $prev
    }
}

function Test-LocalTcpPort {
    param([int]$Port)
    $client = $null
    try {
        $client = New-Object System.Net.Sockets.TcpClient
        $iar = $client.BeginConnect("127.0.0.1", $Port, $null, $null)
        if ($iar.AsyncWaitHandle.WaitOne(250, $false)) {
            $client.EndConnect($iar)
            return $true
        }
        return $false
    } catch {
        return $false
    } finally {
        if ($client) { $client.Dispose() }
    }
}

function Invoke-LocalHttpProbe {
    param([int]$Port, [string]$Token, [string]$Path)
    $url = "http://127.0.0.1:${Port}${Path}"
    $body = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"win-self-test","version":"0.1.0"}}}'
    $headers = @{
        "Accept" = "application/json, text/event-stream"
    }
    if ($Token) {
        $headers["Authorization"] = "Bearer $Token"
    }
    try {
        $resp = Invoke-WebRequest -UseBasicParsing -Method Post -Uri $url `
            -Headers $headers -ContentType "application/json" -Body $body -TimeoutSec 5
        return @{ Status = [int]$resp.StatusCode; Body = $resp.Content; Error = $null }
    } catch {
        $status = 0
        $errBody = $_.Exception.Message
        if ($_.Exception.Response) {
            try { $status = [int]$_.Exception.Response.StatusCode } catch {}
            try {
                $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
                $errBody = $reader.ReadToEnd()
                $reader.Dispose()
            } catch {}
        }
        return @{ Status = $status; Body = $errBody; Error = $_.Exception.Message }
    }
}

try {
    # ------------------------------------------------------------------
    # [1/5] Config & command check
    # ------------------------------------------------------------------
    Write-Step "[1/5]" "Loading config and checking commands..."
    if (-not (Test-Path $configPath)) {
        $suggestedToken = ([guid]::NewGuid().ToString("N") + [guid]::NewGuid().ToString("N")).Substring(0, 32)
        Write-ErrLine "Config file not found: $configPath"
        Write-Host "           Copy 'bridge.config.example.ps1' to 'bridge.config.local.ps1' and edit it."
        Write-Host "           Suggested random token: $suggestedToken" -ForegroundColor Yellow
        exit 1
    }

    . $configPath
    if (-not $MCP_PORT)      { $MCP_PORT      = 3031 }
    if (-not $WSL_DISTRO)    { $WSL_DISTRO    = "Ubuntu" }
    if (-not $DOCKER_CPUS)   { $DOCKER_CPUS   = "4" }
    if (-not $DOCKER_MEMORY) { $DOCKER_MEMORY = "4g" }

    if (-not $UBUNTU_HOST -or $UBUNTU_HOST.Trim() -eq "") {
        Write-ErrLine "UBUNTU_HOST is empty in bridge.config.local.ps1."
        exit 1
    }
    if (-not $MCP_TOKEN -or $MCP_TOKEN -eq "REPLACE_WITH_RANDOM_TOKEN" -or $MCP_TOKEN.Length -lt 16) {
        Write-ErrLine "MCP_TOKEN must be set (16+ chars) in bridge.config.local.ps1."
        exit 1
    }

    $maskedToken = $MCP_TOKEN.Substring(0, 4) + ("*" * [Math]::Min(8, $MCP_TOKEN.Length - 4)) + " (len=$($MCP_TOKEN.Length))"
    $target = if ($UBUNTU_USER -and $UBUNTU_USER.Trim() -ne "") { "${UBUNTU_USER}@${UBUNTU_HOST}" } else { "$UBUNTU_HOST" }
    Write-Ok "Config loaded: target=$target, port=$MCP_PORT, wsl=$WSL_DISTRO, token=$maskedToken"

    $wslCmd = Get-Command "wsl" -ErrorAction SilentlyContinue
    if (-not $wslCmd) {
        Write-ErrLine "'wsl' not found in PATH."
        exit 1
    }
    Write-Ok "wsl: $($wslCmd.Source)"

    $sshCmd = Get-Command "ssh" -ErrorAction SilentlyContinue
    if (-not $sshCmd) {
        Write-ErrLine "'ssh' not found in PATH."
        exit 1
    }
    Write-Ok "ssh: $($sshCmd.Source)"

    # ------------------------------------------------------------------
    # [2/5] Verify native Docker Engine inside WSL2 & ensure image exists
    # ------------------------------------------------------------------
    Write-Step "[2/5]" "Checking native /usr/bin/docker inside WSL2 ($WSL_DISTRO)..."
    $dockerVer = (& wsl -d $WSL_DISTRO -- bash -lc "/usr/bin/docker info --format '{{.ServerVersion}}' 2>&1" | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) {
        Write-ErrLine "Native /usr/bin/docker is not ready in WSL2 ($WSL_DISTRO): $dockerVer"
        Write-Host "           Install native Docker Engine in WSL2 first (M0):" -ForegroundColor Yellow
        Write-Host '           wsl -d Ubuntu -- bash -lc ''sudo apt-get update && sudo apt-get install -y docker.io && sudo usermod -aG docker "$USER" && sudo systemctl enable --now docker''' -ForegroundColor Gray
        exit 1
    }
    Write-Ok "WSL2 native Docker Engine ready (server v$dockerVer)"

    & wsl -d $WSL_DISTRO -- bash -lc "/usr/bin/docker image inspect '$IMAGE_NAME' >/dev/null 2>&1"
    $imageExists = ($LASTEXITCODE -eq 0)

    if ($Rebuild -or -not $imageExists) {
        Write-Step "[2/5]" "Building Docker image '$IMAGE_NAME' (first run takes a few minutes)..."
        $dockerCtxSlash = $dockerCtxWin -replace '\\', '/'
        $dockerCtxWsl = (& wsl -d $WSL_DISTRO -- wslpath -a -u "$dockerCtxSlash" | Out-String).Trim()
        if ($LASTEXITCODE -ne 0 -or -not $dockerCtxWsl) {
            Write-ErrLine "Failed to convert Docker context path to WSL path: $dockerCtxWin"
            exit 1
        }
        Write-Host "           context: $dockerCtxWsl" -ForegroundColor Gray
        & wsl -d $WSL_DISTRO -- bash -lc "/usr/bin/docker build -t '$IMAGE_NAME' '$dockerCtxWsl'"
        if ($LASTEXITCODE -ne 0) {
            Write-ErrLine "Docker build failed."
            exit 1
        }
        Write-Ok "Docker image '$IMAGE_NAME' built successfully."
    } else {
        Write-Ok "Docker image '$IMAGE_NAME' already present (pass -Rebuild to rebuild)."
    }

    # ------------------------------------------------------------------
    # [3/5] Start isolated build123d-mcp container on 127.0.0.1:$MCP_PORT
    # ------------------------------------------------------------------
    Write-Step "[3/5]" "Starting isolated container '$CONTAINER_NAME' on 127.0.0.1:$MCP_PORT ..."

    # Stop any leftover container with the same name (ignore if not present)
    $null = Invoke-WslCmd @("-d", $WSL_DISTRO, "--", "/usr/bin/docker", "rm", "-f", $CONTAINER_NAME)

    # Ensure named volume exists
    $volRes = Invoke-WslCmd @("-d", $WSL_DISTRO, "--", "/usr/bin/docker", "volume", "create", $VOLUME_NAME)
    if ($volRes.ExitCode -ne 0) {
        Write-ErrLine "Failed to create volume '$VOLUME_NAME': $($volRes.Output)"
        exit 1
    }

    # Pass MCP_TOKEN via WSLENV so it never appears on any command line or log
    $prevWslEnv = $env:WSLENV
    $prevMcpEnv = $env:MCP_TOKEN
    $env:MCP_TOKEN = $MCP_TOKEN
    $env:WSLENV = if ($prevWslEnv) { "${prevWslEnv}:MCP_TOKEN" } else { "MCP_TOKEN" }
    try {
        $dockerRunArgs = @(
            "-d", $WSL_DISTRO, "--",
            "/usr/bin/docker", "run", "-d",
            "--name", $CONTAINER_NAME,
            "--user", "1000:1000",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges:true",
            "--cpus=$DOCKER_CPUS",
            "--memory=$DOCKER_MEMORY",
            "--memory-swap=$DOCKER_MEMORY",
            "--pids-limit=128",
            "-p", "127.0.0.1:${MCP_PORT}:3031",
            "-v", "${VOLUME_NAME}:/work",
            "-e", "MCP_TOKEN",
            "-e", "BUILD123D_VIEWER_BASE_URL=http://localhost:${MCP_PORT}",
            $IMAGE_NAME
        )
        $runRes = Invoke-WslCmd $dockerRunArgs
        if ($runRes.ExitCode -ne 0) {
            Write-ErrLine "Failed to start container: $($runRes.Output)"
            exit 1
        }
        $cid = $runRes.Output
        $containerStarted = $true
        Write-Ok "Container started (id=$($cid.Substring(0, [Math]::Min(12, $cid.Length))))"

        # Keep a live wsl.exe session attached (docker logs -f) so WSL2 does not auto-shutdown after ~8s idle
        $containerLogOut = Join-Path $env:TEMP "build123d_mcp_${MCP_PORT}.stdout.log"
        $containerLogErr = Join-Path $env:TEMP "build123d_mcp_${MCP_PORT}.stderr.log"
        Remove-Item $containerLogOut, $containerLogErr -Force -ErrorAction SilentlyContinue
        $wslHoldProc = Start-Process -FilePath $wslCmd.Source `
            -ArgumentList @("-d", $WSL_DISTRO, "--", "/usr/bin/docker", "logs", "-f", $CONTAINER_NAME) `
            -PassThru -WindowStyle Hidden `
            -RedirectStandardOutput $containerLogOut `
            -RedirectStandardError  $containerLogErr
        Write-Ok "WSL2 keep-alive attached (PID=$($wslHoldProc.Id))"
    } finally {
        if ($null -ne $prevMcpEnv) { $env:MCP_TOKEN = $prevMcpEnv } else { Remove-Item Env:MCP_TOKEN -ErrorAction SilentlyContinue }
        if ($null -ne $prevWslEnv) { $env:WSLENV = $prevWslEnv } else { Remove-Item Env:WSLENV -ErrorAction SilentlyContinue }
    }

    # Wait for uvicorn inside container to answer GET /healthz (HTTP 200) via WSL2 localhost forwarding
    $ready = $false
    $healthUrl = "http://127.0.0.1:${MCP_PORT}/healthz"
    for ($i = 0; $i -lt 60; $i++) {
        try {
            $hResp = Invoke-WebRequest -UseBasicParsing -Method Get -Uri $healthUrl -TimeoutSec 2
            if ([int]$hResp.StatusCode -eq 200) {
                $ready = $true
                break
            }
        } catch {}
        # Check if container crashed early
        $stRes = Invoke-WslCmd @("-d", $WSL_DISTRO, "--", "/usr/bin/docker", "inspect", "-f", "{{.State.Running}}", $CONTAINER_NAME)
        if ($stRes.ExitCode -eq 0 -and $stRes.Output -eq "false") {
            break
        }
        Start-Sleep -Milliseconds 400
    }
    if (-not $ready) {
        Write-ErrLine "Container did not respond HTTP 200 on $healthUrl."
        Write-Host "           --- Container logs ---" -ForegroundColor DarkGray
        $logRes = Invoke-WslCmd @("-d", $WSL_DISTRO, "--", "/usr/bin/docker", "logs", "--tail", "40", $CONTAINER_NAME)
        if ($logRes.Output) {
            $logRes.Output -split "`r?`n" | ForEach-Object { Write-Host "           $_" -ForegroundColor Gray }
        }
        exit 1
    }
    Write-Ok "Healthy on Windows $healthUrl (via WSL2 localhost forwarding)"

    # ------------------------------------------------------------------
    # [4/5] Local HTTP self-test on Windows (before SSH)
    # ------------------------------------------------------------------
    Write-Step "[4/5]" "Running local MCP HTTP self-test on Windows (127.0.0.1:$MCP_PORT)..."
    $noAuth = Invoke-LocalHttpProbe -Port $MCP_PORT -Token "" -Path "/mcp"
    Write-Host "           No-token POST /mcp  -> HTTP $($noAuth.Status)" -ForegroundColor Gray
    if ($noAuth.Status -eq 401) {
        Write-Ok "Unauthenticated request properly rejected (401)."
    } else {
        Write-WarnLine "Expected HTTP 401 without token, got $($noAuth.Status)."
    }

    $authRes = Invoke-LocalHttpProbe -Port $MCP_PORT -Token $MCP_TOKEN -Path "/mcp"
    $preview = if ($authRes.Body) { $authRes.Body.Substring(0, [Math]::Min(200, $authRes.Body.Length)) } else { "" }
    Write-Host "           Auth POST /mcp      -> HTTP $($authRes.Status) | $preview" -ForegroundColor Gray
    if ($authRes.Status -eq 200) {
        Write-Ok "Windows local MCP self-test passed!"
    } else {
        Write-WarnLine "Windows local self-test did not return HTTP 200."
    }

    Write-Host ""
    Write-Host "           Local 3D Viewer (RTX 4090 WebGL): http://localhost:${MCP_PORT}/viewer/" -ForegroundColor Magenta

    # ------------------------------------------------------------------
    # [5/5] Open SSH reverse tunnel (reuses existing Windows ssh / AG-G3)
    # ------------------------------------------------------------------
    Write-Step "[5/5]" "Opening SSH reverse tunnel to $target (remote 127.0.0.1:$MCP_PORT -> local 127.0.0.1:$MCP_PORT)..."
    $sshArgs = @(
        "-N",
        "-o", "LogLevel=VERBOSE",
        "-o", "ExitOnForwardFailure=yes",
        "-o", "ServerAliveInterval=30",
        "-o", "ServerAliveCountMax=3",
        "-R", "127.0.0.1:${MCP_PORT}:127.0.0.1:${MCP_PORT}"
    )
    if ($SSH_PORT -and "$SSH_PORT".Trim() -ne "") {
        $sshArgs += @("-p", "$SSH_PORT")
    }
    if ($SSH_KEY -and $SSH_KEY.Trim() -ne "") {
        $sshArgs += @("-i", $SSH_KEY)
    }
    $sshArgs += $target

    Write-Host "           cmd: ssh $($sshArgs -join ' ')" -ForegroundColor Gray
    Write-Host "-----------------------------------------------------------------" -ForegroundColor DarkCyan
    Write-Host " Waiting for SSH verbose output ('remote forward success' = OK)." -ForegroundColor Green
    Write-Host " 3D Viewer URL: http://localhost:${MCP_PORT}/viewer/" -ForegroundColor Magenta
    Write-Host " Press Ctrl+C in this window to stop the bridge cleanly." -ForegroundColor Yellow
    Write-Host "-----------------------------------------------------------------" -ForegroundColor DarkCyan

    & $sshCmd.Source @sshArgs
    $sshExit = $LASTEXITCODE
    Write-WarnLine "SSH exited with code $sshExit."
} catch {
    Write-ErrLine "Unhandled error: $($_.Exception.Message)"
    Write-Host $_.ScriptStackTrace -ForegroundColor DarkRed
    exit 1
} finally {
    Write-Host ""
    Write-Step "[CLEANUP]" "Stopping build123d-mcp container..."
    if ($containerStarted) {
        $null = Invoke-WslCmd @("-d", $WSL_DISTRO, "--", "/usr/bin/docker", "rm", "-f", $CONTAINER_NAME)
        Write-Ok "Container '$CONTAINER_NAME' stopped and removed (artifacts preserved in volume '$VOLUME_NAME')."
    }
    if ($wslHoldProc -and -not $wslHoldProc.HasExited) {
        try { Stop-Process -Id $wslHoldProc.Id -Force -ErrorAction SilentlyContinue } catch {}
    }
    if ($TERMINATE_WSL_ON_EXIT) {
        Write-Host "           Terminating WSL2 distro '$WSL_DISTRO' to free RAM..." -ForegroundColor Gray
        & wsl --terminate $WSL_DISTRO 2>$null
        Write-Ok "WSL2 distro '$WSL_DISTRO' terminated."
    }
    Start-Sleep -Milliseconds 300
    if (Test-LocalTcpPort -Port $MCP_PORT) {
        Write-ErrLine "Port 127.0.0.1:$MCP_PORT is STILL open!"
    } else {
        Write-Ok "Port 127.0.0.1:$MCP_PORT is closed (non-resident verified)."
    }
}
