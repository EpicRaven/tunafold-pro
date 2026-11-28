#!/bin/bash

echo "🐟 TunaFold Pro - Installation"
echo "================================"

# Make launcher executable
chmod +x t-fold-pro

# Create necessary directories
mkdir -p logs
mkdir -p static

echo "✓ Installation complete!"
echo ""
echo "To start TunaFold Pro, run:"
echo "  ./t-fold-pro"
echo ""
echo "Then open: http://127.0.0.1:8800"
