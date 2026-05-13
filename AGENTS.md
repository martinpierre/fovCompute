# computeFOV Repository

## Project Overview
Interactive 3D visualization to analyze if a human fits completely within a camera's Field of View (FOV) based on adjustable parameters.

## Key Files
- `fovCompute.py`: Original tkinter-based desktop application
- `fovStreamCompute.py`: Recommended Streamlit web application (more modern interface)
- `main.py`: Original simple FOV visualization (kept for reference)
- `requirements.txt`: Dependencies (numpy, plotley, streamlit)
- `README.md`: Detailed documentation

## How to Run
For the recommended Streamlit version:
```bash
pip install -r requirements.txt
streamlit run fovStreamCompute.py
```

For the tkinter version:
```bash
pip install -r requirements.txt
python fovCompute.py
```

## Features
- Adjustable FOV angles (horizontal and vertical)
- Adjustable camera height (Zcam)
- Selectable human heights (1.65m, 1.75m, 1.85m)
- Selectable test distances (2m, 2.5m, 3m)
- Real-time 3D plot updates
- Visual indication if human is fully visible in FOV (green) or not (red)

## Coordinate System
- Camera positioned at (0, 0, Zcam) looking along +X axis
- Human stands on ground plane (Y=0 for feet)
- FOV extends in Y (horizontal) and Z (vertical) directions from camera
- Distance parameter controls how far along X-axis the human is placed

## Implementation Notes
- Uses Plotly for 3D visualization
- Available in two GUI versions: tkinter (desktop) and Streamlit (web)
- FOV visualized as frustum (pyramid) from camera to test distance
- Human represented as vertical rectangle at test distance
- Visibility check compares human boundaries to FOV boundaries

## Testing
Manual verification through GUI interaction. No automated tests.