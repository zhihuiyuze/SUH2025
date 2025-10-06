@echo off
REM Windows Deployment Script

echo 🚀 Abu Dhabi Route Recommender Deployment Script
echo ==========================================

echo.
echo Select deployment type:
echo 1. Streamlit Cloud (Recommended)
echo 2. Heroku
echo 3. Docker  
echo 4. Local Lightweight Test
echo.

set /p choice="Please enter your choice (1-4): "

if "%choice%"=="1" (
    echo.
    echo 📱 Streamlit Cloud Deployment Preparation...
    echo ==========================================
    echo 1. Ensure code is uploaded to GitHub repository
    echo 2. Visit https://share.streamlit.io/
    echo 3. Click "New app"
    echo 4. Connect GitHub repository
    echo 5. Main file selection: app_lightweight.py
    echo 6. Requirements file: requirements_lightweight.txt
    echo 7. Click "Deploy!"
    echo.
    echo ✅ Streamlit Cloud deployment preparation complete!
    echo 💡 Tip: Lightweight version is best for online demos
    
) else if "%choice%"=="2" (
    echo.
    echo 🔴 Heroku Deployment Preparation...
    echo ==========================================
    echo web: streamlit run app_lightweight.py --server.port=$PORT --server.enableCORS=false > Procfile_heroku
    echo ✅ Heroku configuration file created
    echo.
    echo Run the following commands to complete deployment:
    echo heroku login
    echo heroku create your-app-name
    echo git add .
    echo git commit -m "Deploy to Heroku"
    echo git push heroku main
    
) else if "%choice%"=="3" (
    echo.
    echo 🐳 Docker Deployment...
    echo ==========================================
    echo Building Docker image...
    docker build -t abu-dhabi-routes .
    echo.
    echo ✅ Docker image build complete
    echo Run the following command to start container:
    echo docker run -p 8501:8501 abu-dhabi-routes
    
) else if "%choice%"=="4" (
    echo.
    echo 💻 Starting local lightweight version...
    echo ==========================================
    .\.venv\Scripts\streamlit.exe run app_lightweight.py --server.port=8502
    
) else (
    echo ❌ Invalid selection, please re-run the script
)

echo.
echo 📋 Deployment File Check:
if exist requirements_lightweight.txt (echo ✅ requirements_lightweight.txt) else (echo ❌ requirements_lightweight.txt missing)
if exist app_lightweight.py (echo ✅ app_lightweight.py) else (echo ❌ app_lightweight.py missing)
if exist Dockerfile (echo ✅ Dockerfile) else (echo ❌ Dockerfile missing)
if exist Procfile (echo ✅ Procfile) else (echo ❌ Procfile missing)

echo.
echo 🌟 Deployment Recommendations:
echo 💡 Lightweight version (app_lightweight.py) is best for online deployment
echo 💡 Complete version (main.py) requires full dataset, suitable for local demos
echo 💡 Streamlit Cloud provides free hosting, easiest to use
echo 💡 Ensure GitHub repository is public to use Streamlit Cloud

pause