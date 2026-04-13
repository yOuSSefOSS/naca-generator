from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QSlider, QLineEdit
from PyQt6.QtCore import Qt

class DualInputWidget(QWidget):
    def __init__(self, label_text, min_val, max_val, step, default_val, parent=None):
        super().__init__(parent)
        self.min_val = min_val
        self.max_val = max_val
        self.step = step
        self.multiplier = 1000 if isinstance(step, float) else 1  # For integer sliders with float values

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.label = QLabel(label_text)
        self.label.setMinimumWidth(80)
        
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setMinimum(int(self.min_val * self.multiplier))
        self.slider.setMaximum(int(self.max_val * self.multiplier))
        self.slider.setValue(int(default_val * self.multiplier))
        self.slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        
        self.textbox = QLineEdit(str(default_val))
        self.textbox.setMaximumWidth(60)
        
        layout.addWidget(self.label)
        layout.addWidget(self.slider)
        layout.addWidget(self.textbox)
        
        # Connect signals
        self.slider.valueChanged.connect(self._on_slider_changed)
        self.textbox.textChanged.connect(self._on_text_changed)
        
        # Connect an external slot for value updates
        self.on_value_changed = None

    def _on_slider_changed(self, value):
        real_value = value / self.multiplier
        self.textbox.blockSignals(True)
        if isinstance(self.step, float):
            self.textbox.setText(f"{real_value:.3f}")
        else:
            self.textbox.setText(str(int(real_value)))
        self.textbox.blockSignals(False)
        if self.on_value_changed:
            self.on_value_changed(real_value)

    def _on_text_changed(self, text):
        try:
            val = float(text)
            if self.min_val <= val <= self.max_val:
                self.slider.blockSignals(True)
                self.slider.setValue(int(val * self.multiplier))
                self.slider.blockSignals(False)
                if self.on_value_changed:
                    self.on_value_changed(val)
        except ValueError:
            pass
            
    def get_value(self):
        try:
            return float(self.textbox.text())
        except ValueError:
            return self.min_val

    def set_value(self, val, trigger_callback=True):
        saved = self.on_value_changed
        if not trigger_callback:
            self.on_value_changed = None
            
        self.textbox.setText(str(val))
        
        if not trigger_callback:
            self.on_value_changed = saved

