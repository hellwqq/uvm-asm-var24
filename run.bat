@echo off
rem Скрипт запуска: run.bat test ^| asm ^<src^> ^<out^> [-t]
cd /d "%~dp0"
if "%1"=="test" (
  python -m unittest discover -s tests -v
) else if "%1"=="asm" (
  python -m src.assembler %2 %3 %4
) else (
  echo Usage: run.bat test ^| asm SRC OUT [-t]
)
