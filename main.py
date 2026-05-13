import plotly.graph_objects as go
import numpy as np

fov_h, fov_v = 80, 60
distances = [2, 2.5, 3]

# --- Paramètres du squelette (rectangle de 2m de hauteur) ---
skeleton_height = 2.0  # Hauteur du squelette (en mètres)
skeleton_width = 0.5   # Largeur du squelette (en mètres)

fig = go.Figure()

# Ajouter la caméra
fig.add_trace(go.Scatter3d(
    x=[0], y=[0], z=[0],
    mode='markers',
    marker=dict(size=10, color='red'),
    name='Caméra'
))

# Tracer le FOV et le squelette
for d in distances:
    x_h = d * np.tan(np.radians(fov_h)/2)
    y_v = d * np.tan(np.radians(fov_v)/2)

    # FOV (cercle)
    theta = np.linspace(0, 2*np.pi, 100)
    x = x_h * np.cos(theta)
    y = y_v * np.sin(theta)
    z = np.full_like(x, d)
    fig.add_trace(go.Scatter3d(x=x, y=y, z=z, mode='lines', line=dict(color='blue'), name=f'FOV à {d}m'))

    # Squelette (rectangle)
    skeleton_x = [-skeleton_width/2, skeleton_width/2, skeleton_width/2, -skeleton_width/2, -skeleton_width/2]
    skeleton_y = [0, 0, 0, 0, 0]
    skeleton_z = [d, d, d + skeleton_height, d + skeleton_height, d]
    fig.add_trace(go.Scatter3d(x=skeleton_x, y=skeleton_y, z=skeleton_z, mode='lines', line=dict(color='green'), name=f'Squelette à {d}m'))

fig.update_layout(
    scene=dict(
        xaxis_title='X (m)',
        yaxis_title='Y (m)',
        zaxis_title='Z (m)',
        aspectmode='data'
    ),
    title='FOV + Squelette (interactif)'
)

fig.show()