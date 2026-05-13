import numpy as np
import plotly.graph_objects as go
import tkinter as tk
from tkinter import ttk

# Default values
DEFAULT_FOV_H = 80  # degrees
DEFAULT_FOV_V = 60  # degrees
DEFAULT_ZCAM = 1.3  # meters
DEFAULT_HUMAN_HEIGHT = 1.75  # meters
DEFAULT_TEST_DISTANCE = 2.0  # meters

# Human width (shoulder width)
HUMAN_WIDTH = 0.5  # meters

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
        width=800,
        height=600,
        margin=dict(l=0, r=0, b=0, t=40)
    )
    
    return fig

class FOVApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Analyse du FOV de la Caméra")
        
        # Variables for the controls
        self.fov_h_var = tk.DoubleVar(value=DEFAULT_FOV_H)
        self.fov_v_var = tk.DoubleVar(value=DEFAULT_FOV_V)
        self.zcam_var = tk.DoubleVar(value=DEFAULT_ZCAM)
        self.human_height_var = tk.DoubleVar(value=DEFAULT_HUMAN_HEIGHT)
        self.test_distance_var = tk.DoubleVar(value=DEFAULT_TEST_DISTANCE)
        
        # Create GUI
        self.create_widgets()
        
        # Initial plot
        self.update_plot()
    
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Analyse du FOV de la Caméra", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # FOV Horizontal
        ttk.Label(main_frame, text="FOV Horizontal (°):").grid(row=1, column=0, sticky=tk.W, pady=5)
        fov_h_scale = ttk.Scale(main_frame, from_=10, to=120, variable=self.fov_h_var, orient=tk.HORIZONTAL, length=200)
        fov_h_scale.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        fov_h_label = ttk.Label(main_frame, textvariable=self.fov_h_var)
        fov_h_label.grid(row=1, column=2, sticky=tk.W, pady=5, padx=(10, 0))
        
        # FOV Vertical
        ttk.Label(main_frame, text="FOV Vertical (°):").grid(row=2, column=0, sticky=tk.W, pady=5)
        fov_v_scale = ttk.Scale(main_frame, from_=10, to=120, variable=self.fov_v_var, orient=tk.HORIZONTAL, length=200)
        fov_v_scale.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        fov_v_label = ttk.Label(main_frame, textvariable=self.fov_v_var)
        fov_v_label.grid(row=2, column=2, sticky=tk.W, pady=5, padx=(10, 0))
        
        # Camera Height
        ttk.Label(main_frame, text="Hauteur Caméra Zcam (m):").grid(row=3, column=0, sticky=tk.W, pady=5)
        zcam_scale = ttk.Scale(main_frame, from_=0.5, to=2.5, variable=self.zcam_var, orient=tk.HORIZONTAL, length=200)
        zcam_scale.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        zcam_label = ttk.Label(main_frame, textvariable=self.zcam_var)
        zcam_label.grid(row=3, column=2, sticky=tk.W, pady=5, padx=(10, 0))
        
        # Human Height
        ttk.Label(main_frame, text="Taille de l'humain (m):").grid(row=4, column=0, sticky=tk.W, pady=5)
        human_height_combo = ttk.Combobox(main_frame, textvariable=self.human_height_var, values=[1.65, 1.75, 1.85], state="readonly", width=10)
        human_height_combo.grid(row=4, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        # Test Distance
        ttk.Label(main_frame, text="Distance de test (m):").grid(row=5, column=0, sticky=tk.W, pady=5)
        test_distance_combo = ttk.Combobox(main_frame, textvariable=self.test_distance_var, values=[2.0, 2.5, 3.0], state="readonly", width=10)
        test_distance_combo.grid(row=5, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        # Update button
        update_button = ttk.Button(main_frame, text="Mettre à jour le plot", command=self.update_plot)
        update_button.grid(row=6, column=0, columnspan=3, pady=20)
        
        # Status label
        self.status_var = tk.StringVar()
        status_label = ttk.Label(main_frame, textvariable=self.status_var, font=("Arial", 10, "bold"))
        status_label.grid(row=7, column=0, columnspan=3, pady=5)
        
        # Instructions
        instructions = ("Instructions: Ajustez les paramètres ci-dessus et cliquez sur 'Mettre à jour le plot'\n"
                       "L'humain est affiché en vert s'il est complètement visible dans le FOV, rouge sinon.")
        instructions_label = ttk.Label(main_frame, text=instructions, justify=tk.LEFT)
        instructions_label.grid(row=8, column=0, columnspan=3, pady=(10, 0))
    
    def update_plot(self):
        # Get current values
        fov_h = self.fov_h_var.get()
        fov_v = self.fov_v_var.get()
        zcam = self.zcam_var.get()
        human_height = self.human_height_var.get()
        test_distance = self.test_distance_var.get()
        
        # Create plot
        fig = create_fov_plot(fov_h, fov_v, zcam, human_height, test_distance)
        
        # Show plot
        fig.show()
        
        # Update status
        visible = is_human_in_fov(test_distance, fov_h, fov_v, zcam, human_height)
        status_text = f"Statut: {'VISIBLE' if visible else 'NON VISIBLE'} - Humain: {human_height}m, Distance: {test_distance}m, Zcam: {zcam}m, FOV: {fov_h}°x{fov_v}°"
        self.status_var.set(status_text)
        
        # Change color based on visibility
        # Note: tkinter labels don't easily support color changes, so we'll just update the text

if __name__ == "__main__":
    root = tk.Tk()
    app = FOVApp(root)
    root.mainloop()