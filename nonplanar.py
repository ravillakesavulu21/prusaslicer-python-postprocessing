import sys
import re
import math

# Check input
if len(sys.argv) != 2:
    print("Usage: python nonplanar.py <gcode_file>")
    sys.exit(1)

gcode_file = sys.argv[1]

# ---------- PARAMETERS ----------
AMPLITUDE = 0.30      # mm
WAVELENGTH = 20.0     # mm
START_Z = 0.2         # mm
# -------------------------------

# Read G-code
with open(gcode_file, "r", encoding="utf-8", errors="ignore") as f:
    lines = f.readlines()

current_z = 0.0
new_lines = []

for line in lines:

    # Update current Z whenever a Z move is found
    z_match = re.search(r'Z([-+]?\d*\.?\d+)', line)
    if z_match:
        current_z = float(z_match.group(1))

    # Modify only extrusion moves
    if line.startswith("G1") and "E" in line:

        x_match = re.search(r'X([-+]?\d*\.?\d+)', line)

        if x_match and current_z >= START_Z:

            x = float(x_match.group(1))

            # Sinusoidal Z offset
            z_offset = AMPLITUDE * math.sin(
                2 * math.pi * x / WAVELENGTH
            )

            new_z = max(current_z, current_z + z_offset)

            # Replace existing Z or append one
            if "Z" in line:
                line = re.sub(
                    r'Z([-+]?\d*\.?\d+)',
                    f'Z{new_z:.3f}',
                    line
                )
            else:
                line = line.rstrip() + f" Z{new_z:.3f}\n"

    new_lines.append(line)

# Save modified G-code (overwrite original)
with open(gcode_file, "w", encoding="utf-8") as f:
    f.writelines(new_lines)

print("Non-planar G-code generated successfully.")