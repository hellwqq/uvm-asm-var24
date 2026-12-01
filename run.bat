@echo off
rem Usage:
rem   run.bat test                          - run tests
rem   run.bat asm SRC.asm OUT.bin [-t]      - assembler
rem   run.bat vm PROG.bin DUMP.json START:END - interpreter
rem   run.bat demo                          - build and run examples
rem Interpreter: %PYTHON% if set, else "py -3", else "python".
chcp 65001 > nul
cd /d "%~dp0"
setlocal

if defined PYTHON (
  set "PY=%PYTHON%"
) else (
  set "PY=python"
  where py > nul 2> nul && set "PY=py -3"
)
%PY% -c "import sys" > nul 2> nul
if errorlevel 1 goto nopython

if "%1"=="test" goto test
if "%1"=="asm" goto asm
if "%1"=="vm" goto vm
if "%1"=="demo" goto demo
echo Usage: run.bat test ^| asm ^| vm ^| demo
goto :eof

:test
%PY% -m unittest discover -s tests -v
goto :eof

:asm
%PY% -m src.assembler %2 %3 %4
goto :eof

:vm
%PY% -m src.interpreter %2 %3 %4
goto :eof

:demo
if not exist build mkdir build
for /f "tokens=1,2" %%a in (programs\demo.txt) do (
  %PY% -m src.assembler programs\%%a.asm build\%%a.bin
  %PY% -m src.interpreter build\%%a.bin build\%%a.json %%b
)
goto :eof

:nopython
echo Python 3 not found. Install it from https://www.python.org
echo or set the PYTHON variable, e.g.: set PYTHON=C:\Python313\python.exe
exit /b 1
