#!/bin/bash
# Contoh user-data EC2 Ubuntu. Upload project ke /opt/flashmart terlebih dahulu.
set -e
apt-get update -y
apt-get install -y python3 python3-venv python3-pip
cd /opt/flashmart
python3 -m venv .venv
. .venv/bin/activate
pip install -r backend/requirements.txt
nohup python backend/app.py > /var/log/flashmart.log 2>&1 &
