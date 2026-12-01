@echo off
rem Usage:
rem   run.bat test                          - run tests
rem   run.bat asm SRC.asm OUT.bin [-t]      - assembler
rem   run.bat vm PROG.bin DUMP.json START:END - interpreter
rem   run.bat demo                          - build and run examples
chcp 65001 > nul
cd /d "%~dp0"
if "%1"=="test" goto test
if "%1"=="asm" goto asm
if "%1"=="vm" goto vm
if "%1"=="demo" goto demo
echo Usage: run.bat test ^| asm ^| vm ^| demo
goto :eof

:test
python -m unittest discover -s tests -v
goto :eof

:asm
python -m src.assembler %2 %3 %4
goto :eof

:vm
python -m src.interpreter %2 %3 %4
goto :eof

:demo
if not exist build mkdir build
for /f "tokens=1,2" %%a in (programs\demo.txt) do (
  python -m src.assembler programs\%%a.asm build\%%a.bin
  python -m src.interpreter build\%%a.bin build\%%a.json %%b
)
goto :eof
