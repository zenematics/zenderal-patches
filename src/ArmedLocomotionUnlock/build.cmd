@echo off
rem Builds ZenArmedLocomotionUnlock.dll. No CommonLib, no CMake.
setlocal
set "VSROOT=C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools"
set "PATH=C:\Program Files (x86)\Microsoft Visual Studio\Installer;%SystemRoot%\System32;%SystemRoot%"
call "%VSROOT%\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 exit /b 1
cd /d "%~dp0"
if not exist build mkdir build
cl /nologo /std:c++20 /O2 /MT /W4 /EHsc /utf-8 /DNOMINMAX /DWIN32_LEAN_AND_MEAN /LD src\main.cpp /Fobuild\ /Fe:build\ZenArmedLocomotionUnlock.dll /link shell32.lib ole32.lib
if errorlevel 1 exit /b 1
endlocal
