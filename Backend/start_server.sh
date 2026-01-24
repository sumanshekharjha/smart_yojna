
cd "$(dirname "$0")"

# Activate virtual environment
if [ -f "../.venv/bin/activate" ]; then
    source "../.venv/bin/activate"
else
    echo "❌ Virtual environment not found. Creating one..."
    cd ..
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    cd Backend
fi


echo "📦 Checking dependencies..."
python -m pip list | grep -q uvicorn || pip install -r requirements.txt

# Start the server with all interfaces
echo "🚀 Starting Smart Yojana Assistant Server..."
echo "📍 Server: http://localhost:8000"
echo "📍 API: http://localhost:8000/chat"
echo "📍 Docs: http://localhost:8000/docs"

# Run with all interfaces (not just localhost)
python -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
