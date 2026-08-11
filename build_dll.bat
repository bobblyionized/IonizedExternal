@echo off
echo ============================================
echo   Building IonizedAPI.dll (Native Backend)
echo ============================================
echo.

:: Find Visual Studio installation
set VSWHERE="%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
for /f "tokens=*" %%i in ('%VSWHERE% -latest -property installationPath 2^>nul') do set VS_PATH=%%i

if not defined VS_PATH (
    echo ERROR: Visual Studio not found.
    echo Install Visual Studio Build Tools with C++ workload.
    pause
    exit /b 1
)

echo Found VS at: %VS_PATH%
call "%VS_PATH%\VC\Auxiliary\Build\vcvars64.bat"

:: Refresh PATH for CMake
set PATH=%PATH%;%ProgramFiles%\CMake\bin

echo.
echo Configuring CMake...
cd native
if not exist build mkdir build
cd build

cmake .. -G "Visual Studio 17 2022" -A x64
if errorlevel 1 (
    echo CMake configuration failed.
    pause
    exit /b 1
)

echo.
echo Building Release...
cmake --build . --config Release --parallel
if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
)

echo.
echo ============================================
echo   Build complete!
echo   Output: native\build\Release\IonizedAPI.dll
echo ============================================
cd ..\..
pause
