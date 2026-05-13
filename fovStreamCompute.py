import numpy as np
import plotly.graph_objects as go
import streamlit as st

# Default values
DEFAULT_FOV_H = 80  # degrees
DEFAULT_FOV_V = 60  # degrees
DEFAULT_ZCAM = 1.3  # meters
DEFAULT_HUMAN_HEIGHT = 1.75  # meters
DEFAULT_TEST_DISTANCE = 2.0  # meters

# Human width (shoulder width)
HUMAN_WIDTH = 0.5  # meters

st.set_page_config(layout="wide")

def calculate_fov_boundaries(distance, fov_h, fov_v, zcam):
    """
    Calculate FOV boundaries at a given distance from camera.
    
    Args:
        distance: Distance from camera along X-axis (meters)
        fov_h: Horizontal FOV in degrees
        fov_v: Vertical FOV in degrees
        zcam: Camera height above ground (meters)
    
    Returns:
        dict with keys: y_left, y_right, z_bottom, z_top, x_near, x_far
        Note: In our coordinate system:
            - Camera at (0, 0, zcam)
            - Looking along positive X-axis
            - FOV extends in Y (horizontal) and Z (vertical) directions
    """
    # Convert degrees to radians
    fov_h_rad = np.radians(fov_h)
    fov_v_rad = np.radians(fov_v)
    
    # Calculate half-width and half-height at the given distance
    half_width = distance * np.tan(fov_h_rad / 2)
    half_height = distance * np.tan(fov_v_rad / 2)
    
    # FOV boundaries
    # Y ranges from -half_width to +half_width (left/right)
    # Z ranges from zcam - half_height to zcam + half_height (bottom/top)
    # Note: We assume the FOV is centered at the camera's height
    
    return {
        'y_left': -half_width,
        'y_right': half_width,
        'z_bottom': zcam - half_height,
        'z_top': zcam + half_height,
        'x_near': 0,  # Camera position
        'x_far': distance
    }

def is_human_in_fov(distance, fov_h, fov_v, zcam, human_height):
    """
    Check if a human of given height is completely within the FOV at given distance.
    
    Args:
        distance: Distance from camera along X-axis (meters)
        fov_h: Horizontal FOV in degrees
        fov_v: Vertical FOV in degrees
        zcam: Camera height above ground (meters)
        human_height: Height of human (meters)
    
    Returns:
        bool: True if human is completely within FOV
    """
    boundaries = calculate_fov_boundaries(distance, fov_h, fov_v, zcam)
    
    # Human is centered at y=0, extends from y=-HUMAN_WIDTH/2 to y=+HUMAN_WIDTH/2
    human_y_left = -HUMAN_WIDTH / 2
    human_y_right = HUMAN_WIDTH / 2
    
    # Human stands on ground (y=0 for feet), so z from 0 to human_height
    human_z_bottom = 0
    human_z_top = human_height
    
    # Check if human fits within FOV boundaries
    fits_horizontally = (human_y_left >= boundaries['y_left'] and 
                        human_y_right <= boundaries['y_right'])
    fits_vertically = (human_z_bottom >= boundaries['z_bottom'] and 
                      human_z_top <= boundaries['z_top'])
    
    return fits_horizontally and fits_vertically

def create_fov_plot(fov_h, fov_v, zcam, human_height, test_distance):
    """
    Create a 3D plot showing the camera, FOV, and human.
    
    Args:
        fov_h: Horizontal FOV in degrees
        fov_v: Vertical FOV in degrees
        zcam: Camera height above ground (meters)
        human_height: Height of human (meters)
        test_distance: Distance to place human (meters)
    
    Returns:
        plotly.graph_objects.Figure
    """
    fig = go.Figure()
    
    # Add camera
    fig.add_trace(go.Scatter3d(
        x=[0], y=[0], z=[zcam],
        mode='markers',
        marker=dict(size=8, color='red'),
        name='Caméra'
    ))
    
    # Calculate FOV boundaries
    boundaries = calculate_fov_boundaries(test_distance, fov_h, fov_v, zcam)
    
    # Create FOV frustum (pyramid) vertices
    # Near plane (at camera): just a point
    # Far plane (at test_distance): rectangle
    far_y = [boundaries['y_left'], boundaries['y_right'], boundaries['y_right'], boundaries['y_left'], boundaries['y_left']]
    far_z = [boundaries['z_bottom'], boundaries['z_bottom'], boundaries['z_top'], boundaries['z_top'], boundaries['z_bottom']]
    far_x = [test_distance] * 5
    
    # Lines from camera to far plane corners
    # We'll create lines from camera to each corner of the far plane
    corners_y = [boundaries['y_left'], boundaries['y_right'], boundaries['y_right'], boundaries['y_left']]
    corners_z = [boundaries['z_bottom'], boundaries['z_bottom'], boundaries['z_top'], boundaries['z_top']]
    corners_x = [test_distance] * 4
    
    # Add lines for FOV frustum
    for i in range(4):
        fig.add_trace(go.Scatter3d(
            x=[0, test_distance],
            y=[0, corners_y[i]],
            z=[zcam, corners_z[i]],
            mode='lines',
            line=dict(color='blue', width=1),
            showlegend=False,
            hoverinfo='skip'
        ))
    
    # Add far plane rectangle
    fig.add_trace(go.Scatter3d(
        x=far_x,
        y=far_y,
        z=far_z,
        mode='lines',
        line=dict(color='blue', width=2),
        name=f'FOV à {test_distance}m'
    ))
    
    # Add human representation
    human_y = [-HUMAN_WIDTH/2, HUMAN_WIDTH/2, HUMAN_WIDTH/2, -HUMAN_WIDTH/2, -HUMAN_WIDTH/2]
    human_z = [0, 0, human_height, human_height, 0]
    human_x = [test_distance] * 5
    
    # Determine color based on visibility
    visible = is_human_in_fov(test_distance, fov_h, fov_v, zcam, human_height)
    human_color = 'green' if visible else 'red'
    
    fig.add_trace(go.Scatter3d(
        x=human_x,
        y=human_y,
        z=human_z,
        mode='lines',
        line=dict(color=human_color, width=4),
        name=f'Humain ({human_height}m) - {"Visible" if visible else "Non visible"}'
    ))
    
    # Add ground plane reference (at z=0)
    ground_size = max(test_distance * 1.5, 3)  # Make ground plane visible
    ground_x = [-ground_size, ground_size, ground_size, -ground_size, -ground_size]
    ground_y = [-ground_size, -ground_size, ground_size, ground_size, -ground_size]
    ground_z = [0, 0, 0, 0, 0]
    
    fig.add_trace(go.Scatter3d(
        x=ground_x,
        y=ground_y,
        z=ground_z,
        mode='lines',
        line=dict(color='gray', width=1, dash='dash'),
        name='Sol',
        showlegend=False
    ))
    
    # Update layout
    fig.update_layout(
        title=f'FOV Analysis - FOV H: {fov_h}°, FOV V: {fov_v}°, Zcam: {zcam}m',
        scene=dict(
            xaxis_title='Distance X (m)',
            yaxis_title='Y (m)',
            zaxis_title='Z (m)',
            aspectmode='data'
        ),
        width=1600,
        height=1000,
        margin=dict(l=0, r=0, b=0, t=40)
    )
    
    return fig

# Streamlit app
st.title("Analyse du FOV de la Caméra")

# Sidebar for controls
st.sidebar.header("Paramètres")

# FOV Horizontal slider
fov_h = st.sidebar.slider(
    "FOV Horizontal (°)", 
    min_value=10, 
    max_value=120, 
    value=DEFAULT_FOV_H,
    step=1
)

# FOV Vertical slider
fov_v = st.sidebar.slider(
    "FOV Vertical (°)", 
    min_value=10, 
    max_value=120, 
    value=DEFAULT_FOV_V,
    step=1
)

# Camera Height slider
zcam = st.sidebar.slider(
    "Hauteur Caméra Zcam (m)", 
    min_value=0.5, 
    max_value=2.5, 
    value=DEFAULT_ZCAM,
    step=0.05
)

# Human Height selectbox
human_height = st.sidebar.selectbox(
    "Taille de l'humain (m)", 
    options=[1.65, 1.75, 1.85],
    index=1  # Default to 1.75m
)

# Test Distance selectbox
test_distance = st.sidebar.selectbox(
    "Distance de test (m)", 
    options=[2.0, 2.5, 3.0],
    index=0  # Default to 2.0m
)

# Create and display the plot
fig = create_fov_plot(fov_h, fov_v, zcam, human_height, test_distance)
st.plotly_chart(fig, use_container_width=True)

# Display status
visible = is_human_in_fov(test_distance, fov_h, fov_v, zcam, human_height)
if visible:
    st.success(f"✅ Statut: VISIBLE - Humain: {human_height}m, Distance: {test_distance}m, Zcam: {zcam}m, FOV: {fov_h}°x{fov_v}°")
else:
    st.error(f"❌ Statut: NON VISIBLE - Humain: {human_height}m, Distance: {test_distance}m, Zcam: {zcam}m, FOV: {fov_h}°x{fov_v}°")

# Add some explanation
st.caption("""
Instructions: Ajustez les paramètres dans la barre latérale pour voir comment ils affectent la visibilité de l'humain dans le champ de vision de la caméra.
- La caméra est représentée par un point rouge à l'origine (0, 0, Zcam)
- Le FOV est montré par une pyramide bleue dont la base est à la distance de test
- L'humain est représenté par un rectangle : vert si complètement dans le FOV, rouge sinon
- Le plancher est montré en gris en pointillés
""")