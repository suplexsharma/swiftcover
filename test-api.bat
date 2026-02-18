@echo off
REM Quick test script for local API (Windows)

echo Testing Swift Cover Claims API
echo ==================================

echo.
echo 1. Health Check...
curl -s http://localhost:8000/

echo.
echo.
echo 2. Submitting Test Claim...
curl -X POST http://localhost:8000/submit -H "Content-Type: application/json" -d @test-data.json

echo.
echo.
echo 3. Listing Submissions...
curl -s http://localhost:8000/submissions

echo.
echo.
echo Test Complete
pause
