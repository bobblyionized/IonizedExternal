@echo off
setlocal enabledelayedexpansion
echo ============================================
echo   Ionized External — Release Builder
echo ============================================
echo.

:: Get new version from user
set /p NEW_VERSION="Enter new version (e.g. 1.0.1): "
if "%NEW_VERSION%"=="" (
    echo No version entered. Aborting.
    pause
    exit /b 1
)

echo.
echo [1/6] Bumping version to %NEW_VERSION%...

:: Update CURRENT_VERSION in ionized.py
powershell -Command "(Get-Content ionized.py) -replace 'CURRENT_VERSION = \"[^\"]*\"', 'CURRENT_VERSION = \"%NEW_VERSION%\"' | Set-Content ionized.py -Encoding utf8"

:: Update version.json
powershell -Command "$j = Get-Content version.json | ConvertFrom-Json; $j.version = '%NEW_VERSION%'; $j.url = 'https://github.com/bobblyionized/IonizedExternal/releases/download/v%NEW_VERSION%/IonizedExternal.exe'; $j | ConvertTo-Json | Set-Content version.json -Encoding utf8"

echo [2/6] Installing dependencies...
pip install -r requirements.txt -q
if errorlevel 1 (
    echo Failed to install dependencies.
    pause
    exit /b 1
)

echo [3/6] Building executable...
pyinstaller --noconfirm --onefile --windowed --name "IonizedExternal" ionized.py
if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
)

echo [4/6] Copying Xeno engine files...
if exist "xeno_bin\Xeno.dll" (
    xcopy /Y /I "xeno_bin\*.dll" "dist\xeno_bin\" >nul
    echo Copied xeno_bin to dist.
) else (
    echo WARNING: xeno_bin\Xeno.dll not found.
)

echo [5/6] Committing and pushing to GitHub...
git add ionized.py version.json
git commit -m "Release v%NEW_VERSION%"
git push origin main

echo [6/6] Creating GitHub Release v%NEW_VERSION%...
gh release create "v%NEW_VERSION%" "dist\IonizedExternal.exe" --title "Ionized External v%NEW_VERSION%" --notes "Ionized External v%NEW_VERSION%"

echo.
echo ============================================
echo   Release v%NEW_VERSION% complete!
echo   GitHub Release created with exe attached.
echo   version.json updated and pushed.
echo ============================================
pause
