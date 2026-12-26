
OBJECTERASE AI
==============

PROJECT STRUCTURE

frontend/
    index.html
    style.css
    script.js
    vercel.json

backend/
    app.py
    config.py
    requirements.txt
    sam2_tracker.py
    propainter_runner.py
    Dockerfile
    README.txt


BACKEND LOCAL SETUP
===================

1. Install Python 3.11.
2. Install FFmpeg.
3. Open a terminal in backend.
4. Run:

pip install -r requirements.txt

5. Start:

python app.py

6. Open:

http://127.0.0.1:5000


AI MODEL SETUP
==============

SAM 2:
Use the official Meta SAM 2 repository.
Install its required dependencies.
Download a compatible checkpoint.
Configure:

SAM2_CHECKPOINT
SAM2_CONFIG

PROPAINTER:
Use the official ProPainter repository.
Install its compatible dependencies and
pretrained model weights.

Configure:

PROPAINTER_DIR
PROPAINTER_INFERENCE_SCRIPT


IMPORTANT
=========

The supplied backend is an integration scaffold.

SAM 2 tracking is implemented through its
video predictor interface, but has not been
tested with a specific installed model version.

ProPainter inference is deliberately not
implemented yet. Its exact inference command
must be connected to the version you install.

Do not deploy this as a finished AI service
until the inference and output-video stages
have been completed and tested.

A GPU server is recommended.
A small free Render instance is not suitable
for this model workload.
