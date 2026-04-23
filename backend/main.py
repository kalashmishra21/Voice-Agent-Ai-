#!/usr/bin/env python3
"""
Main entry point for the Voice AI Agent backend server.
Run this file to start the Flask application.
"""

if __name__ == '__main__':
    from app import app
    print("=" * 60)
    print("🚀 Starting Voice AI Agent Backend Server")
    print("=" * 60)
    print("📍 Server running at: http://localhost:5000")
    print("📍 API endpoints available at: http://localhost:5000/api")
    print("=" * 60)
    print("\nPress CTRL+C to stop the server\n")
    
    app.run(debug=True, port=5000, host='0.0.0.0')
