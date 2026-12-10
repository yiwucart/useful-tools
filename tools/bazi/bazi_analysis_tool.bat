@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
title Bazi Analysis Tool

echo ================================
echo        八字排盘工具
echo ================================
echo.

set /p BDATE=请输入出生日期(格式 YYYY-MM-DD): 
set /p BTIME=请输入出生时间(格式 HH:MM): 
set /p BGENDER=请输入性别(male/female 或 男/女): 
set /p BFORMAT=输出格式(markdown/json，默认 markdown): 

if "%BFORMAT%"=="" set BFORMAT=markdown

echo.
echo 正在排盘，请稍等...
echo.

python "%~dp0bazi_chart.py" --date %BDATE% --time %BTIME% --gender %BGENDER% --format %BFORMAT%

echo.
echo ================================
echo 运行完成，按任意键退出
echo ================================
pause >nul
endlocal
