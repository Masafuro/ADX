@echo off
chcp 65001 >nul
setlocal EnableExtensions
title ARLE VERSO-2 Field Bridge (USB CDC + UF2)

rem === Configuration (edit as needed) ===
set "BRIDGE_HOST=0.0.0.0"
set "BRIDGE_PORT=8766"
set "BRIDGE_TOKEN=adx-dev-token"
set "CDC_PORT=auto"
rem ======================================

cd /d "%~dp0"

set "PY_CMD="
where python >nul 2>&1
if not errorlevel 1 set "PY_CMD=python"
if not defined PY_CMD (
    where py >nul 2>&1
    if not errorlevel 1 set "PY_CMD=py -3"
)

if not defined PY_CMD (
    echo [ERROR] Python が見つかりませんでした。PATH を確認してください。
    set "EXIT_CODE=1"
    goto :confirm_exit
)

if not exist "%~dp0verso2_bridge.py" (
    echo [ERROR] verso2_bridge.py が同じフォルダに見つかりません: "%~dp0"
    set "EXIT_CODE=1"
    goto :confirm_exit
)

:run_bridge
echo ============================================================
echo  ARLE VERSO-2 Field Bridge (USB CDC-ACM + UF2 Flasher)
echo  Script : %~dp0verso2_bridge.py
echo  Listen : http://%BRIDGE_HOST%:%BRIDGE_PORT%
echo  Port   : CDC=%CDC_PORT% / UF2=auto (RP2350)
echo  停止するには Ctrl+C を押してください
echo ============================================================
echo [この PC の IPv4 アドレス候補]
ipconfig | findstr /i "IPv4"
echo ============================================================
echo.

if defined BRIDGE_TOKEN (
    %PY_CMD% "%~dp0verso2_bridge.py" --host "%BRIDGE_HOST%" --port "%BRIDGE_PORT%" --cdc-port "%CDC_PORT%" --token "%BRIDGE_TOKEN%" %*
) else (
    %PY_CMD% "%~dp0verso2_bridge.py" --host "%BRIDGE_HOST%" --port "%BRIDGE_PORT%" --cdc-port "%CDC_PORT%" %*
)
set "EXIT_CODE=%ERRORLEVEL%"

:confirm_exit
echo.
echo ------------------------------------------------------------
echo ブリッジが停止しました (終了コード: %EXIT_CODE%)
echo ------------------------------------------------------------
set "ANS="
set /p "ANS=終了しますか？ [y=終了 / r=再起動]: "
if /i "%ANS%"=="y" goto :done
if /i "%ANS%"=="r" (
    echo.
    goto :run_bridge
)
echo y (終了) または r (再起動) を入力してください。
goto :confirm_exit

:done
endlocal
exit /b %EXIT_CODE%
