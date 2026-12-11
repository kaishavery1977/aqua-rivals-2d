@echo off
rem Aqua Rivals launcher - runs the game with Python 3.12,
rem the version this project is built for (pygame has no Python 3.15 support yet).
cd /d "%~dp0"
py -3.12 main.py
