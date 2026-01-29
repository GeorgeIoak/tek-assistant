# TekScope Assistant

Voice-friendly automation for a Tektronix MSO2012 (and similar Tek scopes) over USB-TMC.

Features:

- Voice-triggered screenshot capture (`Scope capture with note …`)
- Dark gray annotation band, white text, Segoe UI
- Auto-expanding caption area
- Automatic timestamp + channel settings
- Raw screenshot + metadata + annotated output
- Full SCPI control (absolute + relative adjustments, standard Tek increments)
- Preset system (Gate/Drain, UART TX/RX, I2C SDA/SCL)
- OneDrive-friendly output structure

## Installation

```bash
pip install -r requirements.txt

## Capture with Note
python capture_scope.py "probing the MOSFET gate during turn-off"

This will:

Capture a PNG from the scope

Save it to output/raw/

Save metadata to output/metadata/

Generate an annotated PNG in output/annotated/

Re-annotate later
If you edit the metadata file:

bash
python annotate_image.py mso2012_1738141234
Scope control
bash
python scope_control.py "zoom in"
python scope_control.py "zoom out"
python scope_control.py "set ch1 2v"
python scope_control.py "increase ch1"
python scope_control.py "decrease ch2"
Voice integration
Bind a voice command like:

Scope capture with note probing the MOSFET gate during turn-off.

to:

bash
python capture_scope.py "probing the MOSFET gate during turn-off"
You can then discuss the resulting screenshots and waveforms in your usual workflow.

Code

---

### 5. presets.py

```python
PRESETS = {
    "gate_drain": "CH1 Gate, CH2 Drain",
    "uart": "CH1 TX, CH2 RX",
    "i2c": "CH1 SDA, CH2 SCL",
}