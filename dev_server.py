"""
Simple development server for local testing
Runs both the API and serves the HTML file
"""

import uvicorn
import webbrowser
import threading
import time
from pathlib import Path

def start_api():
    """Start the FastAPI server"""
    print("🚀 Starting FastAPI server...")
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

def open_browser():
    """Open the form in browser after a short delay"""
    time.sleep(2)
    print("\n🌐 Opening form in browser...")
    
    # Get the absolute path to index.html
    html_file = Path(__file__).parent / "index.html"
    webbrowser.open(f"file:///{html_file.absolute()}")
    
    print("\n" + "="*60)
    print("✅ Development server is running!")
    print("="*60)
    print("\n📝 API Documentation: http://localhost:8000/docs")
    print("📊 Health Check: http://localhost:8000/")
    print("🔗 Form: file:///" + str(html_file.absolute()))
    print("\n⚠️  Note: Update the API URL in index.html to http://localhost:8000")
    print("\n❌ Press Ctrl+C to stop the server")
    print("="*60 + "\n")

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║      Swift Cover Claims - Development Server             ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Open browser in a separate thread
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Start API server (blocking)
    try:
        start_api()
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped. Goodbye!")
