@echo off
rem Rebuilds Skyrim Vanity System 1.4.10 (PenguinToast/SkyrimVanitySystem 9f9514f, GPL-3.0) for SE 1.5.97 + AE
rem incl. 1.7.104 against the repo-root lib\CommonLibNG (CommonLibSSE-NG 11), with the Zenderal patches in patches\.
rem Working clone: the gitignored lib\rebuilds\SkyrimVanitySystem. To recreate it:
rem   git clone --recurse-submodules https://github.com/PenguinToast/SkyrimVanitySystem lib\rebuilds\SkyrimVanitySystem
rem   cd lib\rebuilds\SkyrimVanitySystem ^&^& git checkout 9f9514f ^&^& git submodule update --init --recursive
rem   git apply ..\..\..\src\SkyrimVanitySystem\patches\0001-commonlibng-11-build.patch
rem   git apply ..\..\..\src\SkyrimVanitySystem\patches\0002-hide-unwearable-armor.patch
rem   copy ..\..\..\src\SkyrimVanitySystem\zen\* into zen\
rem Output: build-zen\SkyrimVanitySystem.dll, copied to compiled\. Deploy it and data\...\locales\en.json into
rem the MO2 mod "Skyrim Vanity System" (see arch-docs/patches/SkyrimVanitySystem.md).
setlocal
set "VSROOT=C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools"
set "PATH=D:\Claude & Tools\Git\cmd;C:\Program Files (x86)\Microsoft Visual Studio\Installer;%SystemRoot%\System32;%SystemRoot%;%PATH%"
call "%VSROOT%\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 exit /b 1
set "PATH=%VSROOT%\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin;%VSROOT%\Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja;%PATH%"
set "VCPKG_ROOT=%VSROOT%\VC\vcpkg"
set "SRC=%~dp0..\..\lib\rebuilds\SkyrimVanitySystem"
if not exist "%SRC%\zen\CMakeLists.txt" (
    echo lib\rebuilds\SkyrimVanitySystem is missing or not prepared - see the steps at the top of this file.
    exit /b 1
)
cd /d "%SRC%"
cmake -S zen -B build-zen -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_TOOLCHAIN_FILE="%VCPKG_ROOT%\scripts\buildsystems\vcpkg.cmake" -DVCPKG_TARGET_TRIPLET=x64-windows-static -DVCPKG_APPLOCAL_DEPS=OFF
if errorlevel 1 exit /b 1
cmake --build build-zen --config Release
if errorlevel 1 exit /b 1
copy /y build-zen\SkyrimVanitySystem.dll "%~dp0compiled\SkyrimVanitySystem.dll" >nul
endlocal
