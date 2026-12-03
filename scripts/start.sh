#!/bin/bash
set -e
cd "$(dirname "$0")/.."
sudo apt-get update -y
sudo apt-get install -y python3 python3-venv python3-pip
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
python backend/app.py
