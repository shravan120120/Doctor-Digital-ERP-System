@echo off
echo =======================================================
echo Vanshi Care - Network Port Unlocker
echo =======================================================
echo.
echo This script will open TCP Ports 5000 (Backend) and 5500 (Frontend) 
echo in your Windows Firewall so your Phone and iPad can connect to your PC.
echo.

netsh advfirewall firewall add rule name="VanshiCare Backend (Port 5000)" dir=in action=allow protocol=TCP localport=5000
netsh advfirewall firewall add rule name="VanshiCare Frontend (Port 8000)" dir=in action=allow protocol=TCP localport=8000

echo.
echo Success! Your Windows Firewall is now allowing connections.
echo You can close this window.
pause
