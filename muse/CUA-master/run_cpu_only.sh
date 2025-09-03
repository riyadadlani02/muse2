#!/bin/bash

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
else
    echo "Creating new virtual environment..."
    python -m venv .venv
    source .venv/bin/activate
fi

# Install CPU-only dependencies
echo "Installing CPU-only dependencies..."
pip install -r custom_requirements.txt

# Run the modified script
echo "Running the script..."
python owl/run_openai_compatiable_model.py

# Deactivate virtual environment
deactivate
