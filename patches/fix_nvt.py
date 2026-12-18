import os
import re

c_path = "drivers/input/touchscreen/NVT_Touch_X00TD/nt36xxx.c"
h_path = "drivers/input/touchscreen/NVT_Touch_X00TD/nt36xxx.h"

if os.path.exists(c_path) and os.path.exists(h_path):
    with open(c_path, "r") as f:
        c_code = f.read()

    m = re.search(r"gesture_key_array\s*\[\s*\]\s*=\s*\{([^}]+)\}", c_code)
    items = [x.strip() for x in m.group(1).split(",") if x.strip()] if m else []
    arr_len = len(items) if items else 11

    with open(h_path, "r") as f:
        h_code = f.read()

    h_code = re.sub(r"gesture_key_array\s*\[\s*\d*\s*\]", f"gesture_key_array[{arr_len}]", h_code)

    if "nvt_tp_check" not in h_code:
        h_code = "static int nvt_tp_check __maybe_unused = 0;\n" + h_code

    with open(h_path, "w") as f:
        f.write(h_code)
    print(f"NVT patched: array size={arr_len}, added nvt_tp_check")
