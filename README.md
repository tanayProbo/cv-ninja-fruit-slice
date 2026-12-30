# CV Ninja Fruit Slice

![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-5C3EE8?logo=opencv&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

> **Webcam motion-blade arcade slicer game where fast movement pops airborne targets.**

Category: **Interactive Games & Gesture Apps**

## Features

- Spawns colorful ballistic fruit targets with gravity physics
- Motion-mask collision slices targets for points and burst rings
- Live combo/score HUD

## Installation

```bash
git clone https://github.com/tanayProbo/cv-ninja-fruit-slice.git
cd cv-ninja-fruit-slice
pip install -r requirements.txt
```

## Usage

Run with live webcam:

```bash
python main.py
```

Run with an image or video file:

```bash
python main.py --input path/to/video_or_image
```

Run in built-in synthetic demo mode (no webcam required):

```bash
python main.py --demo --save-frame output.png --max-frames 30
```

## Controls

- `r`: Reset score
- `q` or `Esc`: Quit
- `s`: Save a snapshot PNG

## Tech Stack

- Python 3
- OpenCV (`cv2`)
- NumPy

## License

MIT © 2026 [tanayProbo](https://github.com/tanayProbo)
