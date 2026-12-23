@echo off
rem Gera dist\DimScreen Multi.exe
cd /d "%~dp0"
echo [1/2] Gerando icone...
python build_icon.py || goto :erro
echo [2/2] Compilando...
python -m PyInstaller --noconfirm --clean --onefile --windowed --noupx ^
  --name "DimScreen Multi" ^
  --icon icon.ico ^
  --version-file version_info.txt ^
  --exclude-module tkinter --exclude-module unittest --exclude-module email ^
  --exclude-module http --exclude-module xml --exclude-module pydoc ^
  --exclude-module doctest --exclude-module test --exclude-module distutils ^
  --exclude-module setuptools --exclude-module pip --exclude-module PIL ^
  --exclude-module numpy --exclude-module pkg_resources ^
  dimscreen_multi.py || goto :erro
echo.
echo Pronto: dist\DimScreen Multi.exe
pause
exit /b 0
:erro
echo.
echo FALHOU. Veja o erro acima.
pause
exit /b 1
