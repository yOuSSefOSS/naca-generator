import matplotlib
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import matplotlib.gridspec as gridspec
import numpy as np

class AirfoilCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None, width=6, height=8, dpi=100):
        # Apply dark theme rcParams
        matplotlib.rcParams.update({
            'axes.facecolor': '#181825',
            'axes.edgecolor': '#313244',
            'axes.labelcolor': '#bac2de',
            'xtick.color': '#bac2de',
            'ytick.color': '#bac2de',
            'grid.color': '#313244',
            'figure.facecolor': '#181825',
            'text.color': '#cdd6f4'
        })
        
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        
        # GridSpec for splitting Canvas 70/30
        gs = gridspec.GridSpec(3, 1, figure=self.fig, height_ratios=[3, 3, 1])
        
        self.axes = self.fig.add_subplot(gs[0:2, 0])
        self.axes_thickness = self.fig.add_subplot(gs[2, 0])
        
        super().__init__(self.fig)
        self.setParent(parent)
        
        self.axes.set_aspect('equal', adjustable='datalim')
        self.axes.grid(True)
        self.axes_thickness.grid(True)
        self.fig.tight_layout()
        
        self.current_coords = None
        self.current_camber = None
        self.current_thickness = None
        self.current_x = None
        self.current_chord = None
        self.current_title = ""
        
        self.show_camber = False
        self.show_chord = False
        
        # List of dicts for pinned airfoils: [{'coords': (x,y), 'color': c, 'label': name}]
        self.pinned_airfoils = []
        self.color_cycle = ['#a6e3a1', '#f9e2af', '#fab387', '#f38ba8', '#cba6f7', '#89dceb']
        self.pin_counter = 0
        
        self.setup_interactions()
        self.annotation = self.axes.annotate(
            "", xy=(0,0), xytext=(20,20),
            textcoords="offset points",
            bbox=dict(boxstyle="round", fc="w"),
            arrowprops=dict(arrowstyle="->")
        )
        self.annotation.set_visible(False)
        self.scatter_hover = self.axes.scatter([], [], color='red', s=40, zorder=5)

    def setup_interactions(self):
        self.mpl_connect("motion_notify_event", self.on_hover)

    def on_hover(self, event):
        if event.inaxes != self.axes or self.current_coords is None:
            self.annotation.set_visible(False)
            self.scatter_hover.set_visible(False)
            self.draw_idle()
            parent = self.parent()
            if hasattr(parent, 'statusBar'):
                parent.statusBar().showMessage(f"Ready | Mouse (X, Y): {event.xdata or 0:.4f}, {event.ydata or 0:.4f}")
            return
            
        x, y = self.current_coords
        
        # Calculate distance to all points
        distances = np.sqrt((x - event.xdata)**2 + (y - event.ydata)**2)
        min_idx = np.argmin(distances)
        min_dist = distances[min_idx]
        
        if min_dist < 0.05:  # Tolerance for snapping
            closest_x, closest_y = x[min_idx], y[min_idx]
            self.annotation.xy = (closest_x, closest_y)
            self.annotation.set_text(f"({closest_x:.4f}, {closest_y:.4f})")
            self.annotation.set_visible(True)
            self.scatter_hover.set_offsets(np.c_[[closest_x], [closest_y]])
            self.scatter_hover.set_visible(True)
        else:
            self.annotation.set_visible(False)
            self.scatter_hover.set_visible(False)
            
        self.draw_idle()
        
        parent = self.parent()
        if hasattr(parent, 'statusBar'):
            parent.statusBar().showMessage(f"Point | Mouse (X, Y): {event.xdata:.4f}, {event.ydata:.4f}")

    def set_viewport(self, mode):
        if self.current_chord is None: return
        c = self.current_chord
        if mode == "reset":
            if self.current_coords:
                y_max_abs = np.max(np.abs(self.current_coords[1]))
                y_margin = max(y_max_abs * 1.5, 0.2 * c)
            else:
                y_margin = 0.5 * c
            self.axes.set_xlim(-0.1 * c, 1.1 * c)
            self.axes.set_ylim(-y_margin, y_margin)
        elif mode == "leading_edge":
            self.axes.set_xlim(-0.05 * c, 0.25 * c)
            self.axes.set_ylim(-0.15 * c, 0.15 * c)
        elif mode == "trailing_edge":
            self.axes.set_xlim(0.75 * c, 1.05 * c)
            self.axes.set_ylim(-0.15 * c, 0.15 * c)
        self.draw()

    def plot_airfoil(self, x_coords, y_coords, x_camber, y_camber, x_dist, y_thick, chord, title="", aoa=0.0):
        # Apply Angle of Attack (AoA) rotation
        theta = np.deg2rad(-aoa)
        
        # Rotate coordinates
        rx = x_coords * np.cos(theta) - y_coords * np.sin(theta)
        ry = x_coords * np.sin(theta) + y_coords * np.cos(theta)
        
        rcx = x_camber * np.cos(theta) - y_camber * np.sin(theta)
        rcy = x_camber * np.sin(theta) + y_camber * np.cos(theta)
        
        # Rotate chord line ends
        ch_x = np.array([0, chord])
        ch_y = np.array([0, 0])
        r_ch_x = ch_x * np.cos(theta) - ch_y * np.sin(theta)
        r_ch_y = ch_x * np.sin(theta) + ch_y * np.cos(theta)
        
        self.current_coords = (rx, ry)
        self.current_camber = (rcx, rcy)
        self.current_chord_line = (r_ch_x, r_ch_y)
        
        self.current_thickness = y_thick
        self.current_x = x_dist
        self.current_chord = chord
        self.current_title = title
        
        self.refresh_plot()

    def refresh_plot(self):
        self.axes.clear()
        self.axes_thickness.clear()
        self.axes.set_aspect('equal', adjustable='datalim')
        self.axes.grid(True)
        self.axes_thickness.grid(True)
        
        if hasattr(self, 'current_title') and self.current_title:
            self.axes.set_title(self.current_title, fontsize=14, fontweight='bold')
        self.axes_thickness.set_title("Thickness Distribution t(x)", fontsize=10)
        self.axes_thickness.set_xlabel("Chord Position (x)", fontsize=9)
        self.axes_thickness.set_ylabel("Thickness", fontsize=9)
        
        # Plot pinned (ghost) airfoils
        for pin in self.pinned_airfoils:
            px, py = pin['coords']
            color = pin['color']
            label = pin['label']
            self.axes.plot(px, py, color=color, alpha=0.5, linestyle='--', label=label)
            
        # Plot overlays
        if self.show_camber and self.current_camber is not None:
            cx, cy = self.current_camber
            self.axes.plot(cx, cy, color='#a6adc8', linestyle=':', label='Camber')
            
        if self.show_chord and hasattr(self, 'current_chord_line'):
            ch_x, ch_y = self.current_chord_line
            self.axes.plot(ch_x, ch_y, color='#f38ba8', linestyle='-.', label='AoA Chord')
            
        # Plot current airfoil
        if self.current_coords is not None:
            x, y = self.current_coords
            self.axes.plot(x, y, color='#89b4fa', linewidth=2, label='Current')

        # Plot secondary data (thickness)
        if self.current_thickness is not None and self.current_x is not None:
            self.axes_thickness.plot(self.current_x, self.current_thickness, color='#f9e2af', linewidth=1.5)
            self.axes_thickness.set_xlim(0, self.current_chord)
            self.axes_thickness.set_ylim(bottom=0)

        # Draw legend smartly outside plot
        if self.show_camber or self.show_chord or len(self.pinned_airfoils) > 0:
            self.axes.legend(loc='lower left', bbox_to_anchor=(0.0, 1.01), ncol=3, borderaxespad=0, fontsize=8)

        # Re-add annotation and scatter
        self.annotation = self.axes.annotate(
            "", xy=(0,0), xytext=(20,20),
            textcoords="offset points",
            bbox=dict(boxstyle="round", fc="#313244", ec="#bac2de", alpha=0.9),
            arrowprops=dict(arrowstyle="->", color="#cdd6f4")
        )
        self.annotation.set_visible(False)
        self.scatter_hover = self.axes.scatter([], [], color='#f38ba8', s=40, zorder=5)
        self.scatter_hover.set_visible(False)

        self.fig.tight_layout()
        self.draw()

    def pin_current(self):
        if self.current_coords is not None:
            color = self.color_cycle[self.pin_counter % len(self.color_cycle)]
            self.pin_counter += 1
            label = self.current_title if self.current_title else f"Pin {self.pin_counter}"
            self.pinned_airfoils.append({'coords': self.current_coords, 'color': color, 'label': label})
            self.refresh_plot()
            
    def clear_pins(self):
        self.pinned_airfoils = []
        self.pin_counter = 0
        self.refresh_plot()

