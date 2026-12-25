@echo off
setlocal
cd /d "%~dp0backend"
if not exist ".venv\Scripts\python.exe" (
    echo Missing backend virtual environment.
    exit /b 1
)
call ".venv\Scripts\activate.bat"
python -c "import pathlib,sys; expected=(pathlib.Path.cwd()/'.venv').resolve(); assert pathlib.Path(sys.prefix).resolve()==expected; print('Python: '+sys.executable); print('Version: '+sys.version.split()[0])"
if errorlevel 1 exit /b 1
python -m pip --version
if /I "%~1"=="--check" exit /b 0
echo.
echo Study backend environment is active. Use python -m pip to install packages.
cmd /k
