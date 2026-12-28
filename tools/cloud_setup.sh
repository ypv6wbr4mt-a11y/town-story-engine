#!/usr/bin/env bash
# One-shot setup for a Claude cloud session (Linux, no desktop): installs the Python packages, Blender as the
# `bpy` package with a `blender` command stand-in, copies the saved settings, and points the ElevenLabs key at the
# environment's network secret (host api.elevenlabs.io, header xi-api-key). Run from the project folder:
#     bash tools/cloud_setup.sh
set -e
# Fast full-quality render on 4 CPU cores (about 4 s per 1080x1920 frame; it resumes where it stopped if run again):
#   LP_NUM_THREADS=1 EEVEE_SET=shadow_ray_count=3,shadow_step_count=8 python bounce/tools/story_render.py bounce/clips/<name> \
#       --res 1080x1920 --samples 2 --quality preview --jobs 4
cd "$(dirname "$0")/.."
pip install --break-system-packages -q -r requirements.txt edge-tts soundfile pocketsphinx bpy
# drawing without a graphics card: the lavapipe Vulkan driver is ~30 % quicker than software OpenGL
apt-get install -y -q libegl1 libgl1 libgl1-mesa-dri libglx-mesa0 libegl-mesa0 mesa-vulkan-drivers >/dev/null || true
sysctl -qw vm.max_map_count=1048576 || true    # the Vulkan driver leaks ~1000 memory maps per frame; the default limit crashes at frame ~56
install -m 755 tools/cloud_blender.py /usr/local/bin/blender
[ -f settings.json ] || cp my_settings.json settings.json
touch keys.env
grep -q '^ELEVENLABS_API_KEY=.' keys.env || { sed -i '/^ELEVENLABS_API_KEY=/d' keys.env; echo 'ELEVENLABS_API_KEY=proxy-injected' >> keys.env; }
python setup_check.py
