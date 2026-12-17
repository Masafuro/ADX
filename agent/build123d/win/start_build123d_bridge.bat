@echo off
setlocal
echo =================================================================
echo  build123d MCP Bridge Launcher (WSL2 Docker / Non-Resident)
echo =================================================================
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_build123d_bridge.ps1" %*
set EXIT_CODE=%ERRORLEVEL%
echo.
echo =================================================================
echo  Bridge finished (Exit Code: %EXIT_CODE%)
echo =================================================================
pause
endlocal & exit /b %EXIT_CODE%
