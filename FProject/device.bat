@echo off
echo Disconnecting old connections...
adb disconnect

echo Setting up connected device
adb tcpip 5555

echo Waiting for device to initialize
timeout 3

REM Extracting the IP address of the device
FOR /F "tokens=2" %%G IN ('adb shell ip addr show wlan0 2^>nul ^| findstr /R /C:"inet .*brd"') DO set ip=%%G

if "%ip%" NEQ "" (
    set ip=%ip:~0,-3%
    echo Connecting to device with IP %ip%...
    adb connect %ip%:5555
) else (
    echo No Android device connected via USB or no IP found on wlan0.
)

if "%1" NEQ "nopause" pause
