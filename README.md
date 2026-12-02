---
title: Real-Time Air Painter
emoji: 🎨
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 5.23.3
python_version: 3.10
app_file: app.py
pinned: false
---

# Real-Time Air Painter — Gradio + OpenCV

A webcam-based virtual painting demo using OpenCV and MediaPipe hand landmarks.

## Features
- Webcam streaming input
- Index-finger freehand drawing
- Hand landmark visualization and smoothing
- Brush color and size controls
- Eraser, clear, undo, and canvas export preview

## Deploy
1. Create a Space: https://huggingface.co/new-space
2. Select **Gradio** as the SDK.
3. Upload `app.py`, `requirements.txt`, and `README.md` to the repository root.
4. Wait for dependencies to install and the Space to build.
5. Open the app and grant webcam permission.

## Important free-tier note
Hugging Face's current Spaces documentation says Gradio and Docker Spaces on CPU Basic require a paid plan, with a limited ZeroGPU exception for eligible personal accounts. Check your account's current eligibility and the creation page before relying on free hosting.

## Limitations
- Webcam streaming sends frames from the browser to the Space for processing, so network latency can affect drawing smoothness.
- Browser permissions and WebRTC/network support affect webcam access.
- This package has not been verified on a live Space; dependency or runtime adjustments may be needed.
