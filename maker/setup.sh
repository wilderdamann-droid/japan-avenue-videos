#!/bin/bash
# Run once per session. Installs the tools and voices into /tmp/models
set -e
pip install --break-system-packages -q sherpa-onnx==1.12.40 skia-python numpy pillow opencv-python-headless
mkdir -p /tmp/models && cd /tmp/models
B=https://github.com/k2-fsa/sherpa-onnx/releases/download
[ -d kokoro-en-v0_19 ] || curl -sSLf $B/tts-models/kokoro-en-v0_19.tar.bz2 | tar xj
[ -d sherpa-onnx-whisper-base.en ] || curl -sSLf $B/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 | tar xj
echo ready
