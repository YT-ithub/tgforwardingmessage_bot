#!/bin/bash

VENV_DIR="venv"

sudo apt update -y
sudo apt install -y python3 python3-venv python3-pip

if [ ! -d "$VENV_DIR" ]; then
    echo "🔹 Creating virtual environment in ./$VENV_DIR..."
    python3 -m venv $VENV_DIR
fi

$VENV_DIR/bin/pip install --upgrade pip
$VENV_DIR/bin/pip install telethon configparser

echo ""
echo "✅✅✅✅✅✅✅✅✅"
echo "don't forget to edit config.py"
echo "command to run bot:"
echo ""
echo "venv/bin/python tgforwardingmessage_bot.py"

