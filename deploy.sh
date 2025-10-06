#!/bin/bash
# Quick deployment script

echo "🚀 Abu Dhabi Route Recommender Deployment Script"
echo "=========================================="

# Check deployment type
read -p "Choose deployment type (1: Streamlit Cloud, 2: Heroku, 3: Docker, 4: Local Lightweight): " choice

case $choice in
    1)
        echo "📱 Streamlit Cloud deployment preparation..."
        echo "1. Please ensure code is uploaded to GitHub"
        echo "2. Visit https://share.streamlit.io/"
        echo "3. Connect GitHub repository"
        echo "4. Select app_lightweight.py as main file"
        echo "5. Use requirements_lightweight.txt"
        echo "✅ Preparation complete!"
        ;;
    2)
        echo "🔴 Heroku deployment preparation..."
        # Create Heroku-specific Procfile
        echo "web: streamlit run app_lightweight.py --server.port=\$PORT --server.enableCORS=false" > Procfile_heroku
        echo "✅ Heroku configuration file created"
        echo "Run commands:"
        echo "heroku create your-app-name"
        echo "git add ."
        echo "git commit -m 'Deploy to Heroku'"
        echo "git push heroku main"
        ;;
    3)
        echo "🐳 Docker deployment preparation..."
        # Build Docker image
        docker build -t abu-dhabi-routes .
        echo "✅ Docker image build complete"
        echo "Run command:"
        echo "docker run -p 8501:8501 abu-dhabi-routes"
        ;;
    4)
        echo "💻 Starting local lightweight version..."
        streamlit run app_lightweight.py --server.port=8502
        ;;
    *)
        echo "❌ Invalid selection"
        ;;
esac

echo ""
echo "📋 Deployment checklist:"
echo "✅ requirements.txt (or requirements_lightweight.txt)"
echo "✅ Procfile (Heroku)"
echo "✅ Dockerfile (Docker)"
echo "✅ app_lightweight.py (lightweight version)"
echo "✅ main.py (complete version)"
echo ""
echo "🌟 Recommend using lightweight version for online deployment because:"
echo "- 🚀 Faster startup time"
echo "- 💾 Lower memory usage" 
echo "- 🌐 Better suited for cloud platform limits"
echo "- 📱 Maintains complete functionality demo"