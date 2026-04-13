from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
                             QLabel, QComboBox, QCheckBox, QPushButton, QGroupBox, QLineEdit, QScrollArea)
from PyQt6.QtCore import Qt
from plot_canvas import AirfoilCanvas
from ui_components import DualInputWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NACA Airfoil Generator")
        self.resize(1200, 800)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # --- Left Sidebar (25% width) ---
        sidebar_scroll = QScrollArea()
        sidebar_scroll.setWidgetResizable(True)
        sidebar_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        sidebar = QWidget()
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        sidebar_layout.setContentsMargins(15, 15, 15, 15)
        sidebar_layout.setSpacing(15)
        
        sidebar_scroll.setWidget(sidebar)
        
        # Series Selection
        self.series_combo = QComboBox()
        self.series_combo.addItems(["4-Digit Series", "5-Digit Series", "6-Series"])
        sidebar_layout.addWidget(QLabel("NACA Series:"))
        sidebar_layout.addWidget(self.series_combo)
        
        # 4-Digit Parameters Group
        self.group_4digit = QGroupBox("4-Digit Parameters")
        layout_4d = QVBoxLayout(self.group_4digit)
        layout_4d.setSpacing(10)
        
        # Direct Input
        self.naca_input_layout = QHBoxLayout()
        self.naca_input_layout.addWidget(QLabel("NACA: "))
        self.naca_input = QLineEdit("2412")
        self.naca_input.setMaximumWidth(80)
        self.naca_input_layout.addWidget(self.naca_input)
        self.naca_input_layout.addStretch()
        layout_4d.addLayout(self.naca_input_layout)
        
        self.input_m = DualInputWidget("Camber (M)", 0.0, 9.5, 0.1, 2.0)
        self.input_p = DualInputWidget("Position (P)", 0.0, 9.0, 0.1, 4.0)
        self.input_t = DualInputWidget("Thickness (T)", 1.0, 40.0, 0.1, 12.0)
        
        layout_4d.addWidget(self.input_m)
        layout_4d.addWidget(self.input_p)
        layout_4d.addWidget(self.input_t)
        sidebar_layout.addWidget(self.group_4digit)
        
        # Resolution & Logic Group
        group_logic = QGroupBox("Engineering Options")
        layout_logic = QVBoxLayout(group_logic)
        layout_logic.setSpacing(10)
        
        self.resolution_combo = QComboBox()
        self.resolution_combo.addItems(["Cosine (Half)", "Cosine (Full)", "Linear"])
        layout_logic.addWidget(QLabel("Point Spacing:"))
        layout_logic.addWidget(self.resolution_combo)
        
        self.input_points = DualInputWidget("Num Points", 10, 500, 1, 100)
        layout_logic.addWidget(self.input_points)
        
        self.close_te_check = QCheckBox("Force Closed Trailing Edge")
        layout_logic.addWidget(self.close_te_check)
        
        self.input_chord = DualInputWidget("Chord (mm)", 1.0, 2000.0, 1.0, 100.0)
        layout_logic.addWidget(self.input_chord)
        
        sidebar_layout.addWidget(group_logic)
        
        # Canvas Tools Group
        group_tools = QGroupBox("Canvas Tools")
        layout_tools = QVBoxLayout(group_tools)
        layout_tools.setSpacing(10)
        
        # Add AoA
        self.input_aoa = DualInputWidget("Angle of Attack (deg)", -30.0, 30.0, 0.5, 0.0)
        layout_tools.addWidget(self.input_aoa)
        
        self.show_camber_check = QCheckBox("Show Mean Camber Line")
        self.show_chord_check = QCheckBox("Show Chord Line")
        self.pin_btn = QPushButton("Pin Current Airfoil (Ghost)")
        self.clear_pins_btn = QPushButton("Clear Pins")
        
        layout_tools.addWidget(self.show_camber_check)
        layout_tools.addWidget(self.show_chord_check)
        layout_tools.addWidget(self.pin_btn)
        layout_tools.addWidget(self.clear_pins_btn)
        
        sidebar_layout.addWidget(group_tools)
        
        # Viewport Group
        group_view = QGroupBox("Camera View")
        layout_view = QHBoxLayout(group_view)
        layout_view.setSpacing(5)
        
        self.btn_view_reset = QPushButton("Reset")
        self.btn_view_le = QPushButton("LE Zoom")
        self.btn_view_te = QPushButton("TE Zoom")
        
        layout_view.addWidget(self.btn_view_reset)
        layout_view.addWidget(self.btn_view_le)
        layout_view.addWidget(self.btn_view_te)
        
        sidebar_layout.addWidget(group_view)
        
        # Export Tools
        group_export = QGroupBox("Export Data")
        layout_export = QVBoxLayout(group_export)
        layout_export.setSpacing(10)
        
        self.btn_export_csv = QPushButton("Export Coordinates (.csv)")
        self.btn_export_png = QPushButton("Export Plot Image (.png)")
        
        layout_export.addWidget(self.btn_export_csv)
        layout_export.addWidget(self.btn_export_png)
        
        sidebar_layout.addWidget(group_export)
        
        sidebar_layout.addStretch()
        
        # --- Main Canvas (75% width) ---
        self.canvas = AirfoilCanvas(self, width=8, height=8, dpi=100)
        
        # Add to main layout (1:3 ratio)
        main_layout.addWidget(sidebar_scroll, stretch=1)
        main_layout.addWidget(self.canvas, stretch=3)
        
        # Status Bar
        self.statusBar().showMessage("Ready | Mouse (X, Y): 0.00, 0.00")

        
        self._setup_connections()
        self.update_airfoil()  # Initial draw

    def _setup_connections(self):
        # Direct Input
        self.naca_input.textChanged.connect(self._on_naca_input_changed)
        
        # Tools
        self.show_camber_check.stateChanged.connect(self._on_tools_changed)
        self.show_chord_check.stateChanged.connect(self._on_tools_changed)
        self.pin_btn.clicked.connect(self.canvas.pin_current)
        self.clear_pins_btn.clicked.connect(self.canvas.clear_pins)
        
        # Camera Actions
        self.btn_view_reset.clicked.connect(lambda: self.canvas.set_viewport("reset"))
        self.btn_view_le.clicked.connect(lambda: self.canvas.set_viewport("leading_edge"))
        self.btn_view_te.clicked.connect(lambda: self.canvas.set_viewport("trailing_edge"))
        
        # Export Actions
        self.btn_export_csv.clicked.connect(self._export_csv)
        self.btn_export_png.clicked.connect(self._export_png)
        
        # Geometry & Options Inputs
        for widget in [self.input_m, self.input_p, self.input_t, self.input_points, self.input_chord, self.input_aoa]:
            widget.on_value_changed = lambda _: self.update_airfoil()

        self.resolution_combo.currentIndexChanged.connect(self.update_airfoil)
        self.close_te_check.stateChanged.connect(lambda _: self.update_airfoil())


    def _on_naca_input_changed(self, text):
        clean_text = text.upper().replace("NACA", "").strip()
        if len(clean_text) == 4 and clean_text.isdigit():
            # Valid Input -> Clear error styling
            self.naca_input.setStyleSheet("")
            
            m = float(clean_text[0])
            p = float(clean_text[1])
            t = float(clean_text[2:4])
            
            self.input_m.set_value(m, trigger_callback=False)
            self.input_p.set_value(p, trigger_callback=False)
            self.input_t.set_value(t, trigger_callback=True)
        else:
            # Invalid Input -> Red border
            self.naca_input.setStyleSheet("border: 1px solid #f38ba8; background-color: #311c27;")

    def _on_tools_changed(self):
        self.canvas.show_camber = self.show_camber_check.isChecked()
        self.canvas.show_chord = self.show_chord_check.isChecked()
        self.canvas.refresh_plot()
        
    def _export_csv(self):
        if not self.canvas.current_coords:
            self.statusBar().showMessage("Error: No airfoil data to export.")
            return
            
        from PyQt6.QtWidgets import QFileDialog
        import csv
        
        file_path, _ = QFileDialog.getSaveFileName(self, "Export Coordinates", "", "CSV Files (*.csv);;Text Files (*.txt)")
        if file_path:
            x, y = self.canvas.current_coords
            try:
                with open(file_path, mode='w', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow(['X', 'Y'])
                    for i in range(len(x)):
                        writer.writerow([f"{x[i]:.6f}", f"{y[i]:.6f}"])
                self.statusBar().showMessage(f"Successfully exported coordinates to {file_path}")
            except Exception as e:
                self.statusBar().showMessage(f"Export Error: {str(e)}")
                
    def _export_png(self):
        if not self.canvas.current_coords:
            self.statusBar().showMessage("Error: No airfoil data to export.")
            return
            
        from PyQt6.QtWidgets import QFileDialog
        
        file_path, _ = QFileDialog.getSaveFileName(self, "Export Plot Image", "", "PNG Images (*.png);;SVG Vector (*.svg)")
        if file_path:
            try:
                self.canvas.fig.savefig(file_path, dpi=300, bbox_inches='tight')
                self.statusBar().showMessage(f"Successfully exported image to {file_path}")
            except Exception as e:
                self.statusBar().showMessage(f"Export Error: {str(e)}")

    def update_airfoil(self):
        series = self.series_combo.currentText()
        if series == "4-Digit Series":
            from naca_math import calculate_naca4
            m = self.input_m.get_value()
            p = self.input_p.get_value()
            t = self.input_t.get_value()
            c = self.input_chord.get_value()
            aoa = self.input_aoa.get_value()
            pts = int(self.input_points.get_value())
            spacing = self.resolution_combo.currentText()
            close_te = self.close_te_check.isChecked()
            
            naca_name = f"NACA {int(m)}{int(p)}{int(t):02d}"
            
            self.naca_input.blockSignals(True)
            self.naca_input.setText(f"{int(m)}{int(p)}{int(t):02d}")
            self.naca_input.blockSignals(False)
            
            try:
                # Get the new 5 element tuple resolving x position distribution and y thickness distribution
                coords_x, coords_y, x_dist, y_camber, y_thick = calculate_naca4(
                    m, p, t, c=c, num_points=pts, spacing=spacing, close_te=close_te
                )
                
                self.canvas.plot_airfoil(
                    coords_x, coords_y, x_dist, y_camber, x_dist, y_thick, 
                    float(c), title=naca_name, aoa=aoa
                )
            except Exception as e:
                self.statusBar().showMessage(f"Error generating airfoil: {str(e)}")


