#!/usr/bin/env bash
# One-shot setup for a Claude cloud session (Linux, no desktop): installs the Python packages, Blender as the
# `bpy` package with a `blender` command stand-in, copies the saved settings, and points the ElevenLabs key at the
# environment's network secret (host api.elevenlabs.io, header xi-api-key). Run from the project folder:
#     bash tools/cloud_setup.sh
set -e
cd "$(dirname "$0")/.."
pip install --break-system-packages -q -r requirements.txt edge-tts soundfile pocketsphinx bpy
install -m 755 tools/cloud_blender.py /usr/local/bin/blender
[ -f settings.json ] || cp my_settings.json settings.json
touch keys.env
grep -q '^ELEVENLABS_API_KEY=.' keys.env || { sed -i '/^ELEVENLABS_API_KEY=/d' keys.env; echo 'ELEVENLABS_API_KEY=proxy-injected' >> keys.env; }
python setup_check.py
