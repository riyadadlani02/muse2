#!/bin/bash

# Check if we're on macOS
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "Detected macOS system"
    
    # Check if Homebrew is installed
    if ! command -v brew &> /dev/null; then
        echo "Homebrew not found. You need to install Homebrew first."
        echo "Visit https://brew.sh for installation instructions."
        echo "Or run: /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        read -p "Would you like to skip PyAudio installation and continue? (y/n) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    else
        # Install PortAudio with Homebrew
        echo "Installing PortAudio using Homebrew..."
        brew install portaudio
        
        # Install PyAudio with pip
        echo "Installing PyAudio using pip..."
        pip install --global-option="build_ext" --global-option="-I/opt/homebrew/include" --global-option="-L/opt/homebrew/lib" pyaudio
    fi
fi

# Install the rest of the requirements
echo "Installing remaining requirements..."
uv pip install -r requirements.txt

echo "Installation completed!" 