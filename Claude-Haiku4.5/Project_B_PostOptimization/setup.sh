#!/bin/bash
# Project B - Post-Optimization Setup Script

echo "Setting up Project B - Post-Optimization environment..."

# Create necessary directories
mkdir -p logs
mkdir -p data
mkdir -p results

# Create Python virtual environment (optional)
# python -m venv venv
# source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt -q

# Generate test datasets
echo "Generating test datasets..."
cd data
python generate_dataset.py
cd ..

echo "Setup complete! Run 'bash run_tests.sh' to execute tests."
