@echo off
title Bank Customer Arrival Poisson Validation Website
echo ======================================================================
echo   Validating the Poisson Model for Customer Arrivals at a Bank Branch
echo                Using the Chi-Square Goodness of Fit Test             
echo ======================================================================
echo.
echo Launching Bank Poisson Model Validation Website...
echo.

start "" "%~dp0bank_poisson_validator\index.html"

python "%~dp0launch_website.py"

pause
