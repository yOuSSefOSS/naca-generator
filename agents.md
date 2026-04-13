# Project: Professional NACA Airfoil Generator (Interactive Desktop)

## 1. Visual Layout (Split-Screen)
- **Left Sidebar (25% width):** Control Panel for all inputs.
- **Main Canvas (75% width):** Interactive Matplotlib coordinate grid. MUST have a locked 1:1 Aspect Ratio (no stretching).
- **Bottom Status Bar:** Real-time display of Mouse (X, Y) and error logs.

## 2. Input Logic & Interaction
- **NACA Series Dropdown:** Dynamically update the sidebar based on 4-digit, 5-digit, or 6-series selection.
- **Dual-Input System:** Every parameter (Camber, Position, Thickness) must have a **Slider** AND a **Text Box** linked together.
- **Zero-Latency Updates:** The plot must refresh instantly as any value changes—no "Generate" button.

## 3. Power Features & Engineering Options
- **Resolution Control:** User choice between 'Linear' and 'Cosine (Half/Full)' point spacing.
- **Trailing Edge Logic:** Toggle to "Force Closed" the trailing edge (NACA thickness formula usually leaves it open).
- **Scaling:** Input for 'Chord Length' (e.g., in mm) to scale the unit-1 math to real-world dimensions.
- **Ghosting/Pinning:** A "Pin" button that saves the current airfoil as a transparent grey line for visual comparison with new tweaks.

## 4. Canvas Tools
- **Overlays:** Checkboxes to show/hide the 'Mean Camber Line' and 'Chord Line'.
- **Precision Tooltip:** Show exact (X, Y) coordinates when hovering over the airfoil curve.

## 5. Technical Instructions
- Framework: Python with PyQt6 and Matplotlib.
- Point Distribution: Implement the full Cosine spacing math: $x = \frac{1}{2}(1 - \cos(\theta))$.