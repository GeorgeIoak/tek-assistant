import pyvisa
import sys

def open_scope():
    rm = pyvisa.ResourceManager()
    for r in rm.list_resources():
        if "USB" in r and "INSTR" in r:
            return rm.open_resource(r)
    return None

def set_timebase(scope, value):
    scope.write(f"HORIZONTAL:SCALE {value}")

def zoom_in(scope):
    cur = float(scope.query("HORIZONTAL:SCALE?"))
    scope.write(f"HORIZONTAL:SCALE {cur / 2}")

def zoom_out(scope):
    cur = float(scope.query("HORIZONTAL:SCALE?"))
    scope.write(f"HORIZONTAL:SCALE {cur * 2}")

def set_volts(scope, ch, value):
    scope.write(f"CH{ch}:SCALE {value}")

def next_tek_step_up(v):
    steps = [1e-3, 2e-3, 5e-3,
             1e-2, 2e-2, 5e-2,
             1e-1, 2e-1, 5e-1,
             1, 2, 5, 10]
    for s in steps:
        if s > v:
            return s
    return v

def next_tek_step_down(v):
    steps = [1e-3, 2e-3, 5e-3,
             1e-2, 2e-2, 5e-2,
             1e-1, 2e-1, 5e-1,
             1, 2, 5, 10]
    for s in reversed(steps):
        if s < v:
            return s
    return v

def volts_up(scope, ch):
    cur = float(scope.query(f"CH{ch}:SCALE?"))
    new = next_tek_step_up(cur)
    scope.write(f"CH{ch}:SCALE {new}")

def volts_down(scope, ch):
    cur = float(scope.query(f"CH{ch}:SCALE?"))
    new = next_tek_step_down(cur)
    scope.write(f"CH{ch}:SCALE {new}")

def main():
    scope = open_scope()
    if not scope:
        print("Scope not found")
        return

    cmd = " ".join(sys.argv[1:]).lower()

    if "zoom in" in cmd:
        zoom_in(scope)
    elif "zoom out" in cmd:
        zoom_out(scope)
    elif "set ch" in cmd and "v" in cmd:
        parts = cmd.split()
        # e.g. "set ch1 2v"
        ch = parts[2].replace("ch", "")
        val = float(parts[3].replace("v", ""))
        set_volts(scope, ch, val)
    elif "increase ch" in cmd:
        # e.g. "increase ch1"
        ch = cmd.split()[2].replace("ch", "")
        volts_up(scope, ch)
    elif "decrease ch" in cmd:
        # e.g. "decrease ch2"
        ch = cmd.split()[2].replace("ch", "")
        volts_down(scope, ch)

    print("Done.")

if __name__ == "__main__":
    main()
