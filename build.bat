@echo off
echo ============================================
echo   Building Ionized External
echo ============================================
echo.

pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo Building executable...
pyinstaller --noconfirm --onefile --windowed ^
    --name "IonizedExternal" ^
    --add-data "icon.ico;." ^
    --icon "icon.ico" ^
    ionized.py

if errorlevel 1 (
    echo.
    echo Build failed.
    pause
    exit /b 1
)

echo.
echo Copying Xeno engine files...
if exist "xeno_bin\Xeno.dll" (
    xcopy /Y /I "xeno_bin\*.dll" "dist\xeno_bin\" >nul
    echo Copied xeno_bin to dist.
) else (
    echo WARNING: xeno_bin\Xeno.dll not found. Run setup_xeno.bat first.
)

echo.
echo ============================================
echo   Build complete!
echo   Output: dist\IonizedExternal.exe
echo           dist\xeno_bin\  (Xeno engine)
echo ============================================
pause
