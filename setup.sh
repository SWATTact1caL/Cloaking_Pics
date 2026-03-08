#!/bin/bash

# Privacy Cloak Quick Start Script for Linux/macOS

set -e

echo ""
echo "=================================================="
echo "Privacy Cloak - Quick Setup"
echo "=================================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install from https://www.python.org/downloads/"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js is not installed"
    echo "Please install from https://nodejs.org/"
    exit 1
fi

echo "[✓] Python 3 and Node.js found"
echo ""

# Backend setup
echo "Setting up Backend..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "  Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "  Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "  Installing dependencies..."
pip install --quiet -r requirements.txt

# Create .env file
if [ ! -f ".env" ]; then
    echo "  Creating .env from template..."
    cp .env.example .env
fi

echo "[✓] Backend ready"
echo ""

# Frontend setup
cd ../frontend
echo "Setting up Frontend..."

# Install dependencies
echo "  Installing dependencies..."
npm install --silent

# Create .env.local
if [ ! -f ".env.local" ]; then
    echo "  Creating .env.local from template..."
    cp .env.example .env.local
fi

echo "[✓] Frontend ready"
echo ""

# Done
cd ..
echo "=================================================="
echo "Setup Complete!"
echo "=================================================="
echo ""
echo "To start the application:"
echo ""
echo "Terminal 1 (Backend):"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""
echo "Terminal 2 (Frontend):"
echo "  cd frontend"
echo "  npm run dev"
echo ""
echo "Then visit: http://localhost:3000"
echo ""
