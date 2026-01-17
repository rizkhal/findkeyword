#!/usr/bin/env bash

set -e

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
  python3 -m venv venv
  echo "📦 Virtual environment created"
fi

# Activate virtual environment
source venv/bin/activate
echo "🚀 Virtual environment activated"

# Upgrade pip
pip install --upgrade pip

# Install dependencies if requirements.txt exists
if [ -f "requirements.txt" ]; then
  pip install -r requirements.txt
  echo "📥 Dependencies installed from requirements.txt"
else
  echo "⚠️  requirements.txt not found"
fi
