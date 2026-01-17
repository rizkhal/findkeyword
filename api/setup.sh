#!/usr/bin/env bash

set -e

# Activate virtual environment
python3 -m venv venv
source venv/bin/activate
echo "🚀 Virtual environment activated"

# Install dependencies if requirements.txt exists
if [ -f "requirements.txt" ]; then
  pip install -r requirements.txt
  echo "📥 Dependencies installed from requirements.txt"
else
  echo "⚠️  requirements.txt not found"
fi
