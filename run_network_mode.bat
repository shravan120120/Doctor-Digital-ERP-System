@echo off
echo ==========================================================
echo Vanshi Care - Network Ready Server
echo ==========================================================
echo.
echo Starting the Backend API (Port 5000)...
start "Vanshi Care Backend" cmd /c "call venv\Scripts\activate && python run.py & pause"
timeout /t 2 > nul

echo.
echo Starting the Frontend Network Web Server (Port 8000)...
start "Vanshi Care Frontend" cmd /c "call venv\Scripts\activate && cd public && python -m http.server 8000 --bind 0.0.0.0 & pause"
timeout /t 2 > nul

echo.
echo ==========================================================
echo SUCCESS!
echo Your Backend API is running on Port 5000.
echo Your Frontend is running on Port 8000.
echo.
:: Dynamically grab the local IPv4 address
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| find "IPv4 Address"') do set LOCAL_IP=%%a
set LOCAL_IP=%LOCAL_IP: =%

echo You can now access the app from your Mobile Phone or iPad
echo perfectly by visiting this exact URL over Wi-Fi:
echo.
echo --^> http://%LOCAL_IP%:8000 ^<--
echo.
echo (Keep the two black Python windows open while using the app)
echo ==========================================================
pause
