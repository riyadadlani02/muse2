#!/bin/bash

# Set up colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== OWL System with Speech-to-Text Setup ===${NC}"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 is not installed. Please install Python 3 and try again.${NC}"
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}pip3 is not installed. Please install pip3 and try again.${NC}"
    exit 1
fi

# Install system dependencies for PyAudio
# echo -e "${YELLOW}Installing system dependencies for PyAudio...${NC}"
# if command -v apt-get &> /dev/null; then
#     # Debian/Ubuntu
#     sudo apt-get update
#     sudo apt-get install -y portaudio19-dev python3-pyaudio
# elif command -v dnf &> /dev/null; then
#     # Fedora
#     sudo dnf install -y portaudio-devel
# elif command -v pacman &> /dev/null; then
#     # Arch Linux
#     sudo pacman -S --noconfirm portaudio
# elif command -v brew &> /dev/null; then
#     # macOS with Homebrew
#     brew install portaudio
# else
#     echo -e "${YELLOW}Could not automatically install PortAudio. You may need to install it manually.${NC}"
# fi

# Install Python dependencies
echo -e "${YELLOW}Installing Python dependencies...${NC}"
pip3 install -r requirements.txt

# Make the run_with_stt.py file executable
chmod +x run_with_stt.py

echo -e "${GREEN}Setup complete! Running OWL with Speech-to-Text...${NC}"
echo -e "${YELLOW}Note: Make sure your microphone is connected and working.${NC}"

# Run the script
python3 run_with_stt.py
