#!/usr/bin/env python3
"""rocm-smi output reformatted to look like nvidia-smi."""

import argparse
import json
import os
import pwd
import re
import subprocess
import sys
import time
from datetime import datetime

COL1, COL2, COL3 = 31, 22, 22
TOTAL = COL1 + COL2 + COL3 + 2  # + 2 internal separators

GREEN = "\x1b[32m"
YELLOW = "\x1b[33m"
ORANGE = "\x1b[38;5;208m"
RED = "\x1b[31m"
RESET = "\x1b[0m"
USE_COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def vlen(s):
    return len(ANSI_RE.sub("", s))


def vljust(s, width):
    pad = width - vlen(s)
    return s + " " * pad if pad > 0 else s


def vtrunc(s, width):
    if vlen(s) <= width:
        return s
    out, visible, i = [], 0, 0
    while i < len(s) and visible < width:
        m = ANSI_RE.match(s, i)
        if m:
            out.append(m.group())
            i = m.end()
        else:
            out.append(s[i])
            i += 1
            visible += 1
    return "".join(out)


def tier_color(value):
    if value is None:
        return None
    if value < 60:
        return GREEN
    elif value < 80:
        return YELLOW
    elif value < 90:
        return ORANGE
    else:
        return RED


def colorize(text, color):
    return f"{color}{text}{RESET}" if color and USE_COLOR else text


def run_json(*args):
    out = subprocess.run(
        ["rocm-smi", "--json", *args], capture_output=True, text=True
    ).stdout
    try:
        return json.loads(out)
    except ValueError:
        return {}


def run_text(*args):
    return subprocess.run(["rocm-smi", *args], capture_output=True, text=True).stdout


def card_ids(data):
    return sorted(k for k in data if re.match(r"^card\d+$", k))


def to_float(val):
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def border(fill="-"):
    return "+" + fill * COL1 + "+" + fill * COL2 + "+" + fill * COL3 + "+"


def full_border(fill="-"):
    return "+" + fill * TOTAL + "+"


def row3(a, b, c):
    return (
        "|" + vljust(vtrunc(a, COL1), COL1)
        + "|" + vljust(vtrunc(b, COL2), COL2)
        + "|" + vljust(vtrunc(c, COL3), COL3)
        + "|"
    )


def full_row(text, align="left"):
    text = text[:TOTAL]
    if align == "center":
        return "|" + text.center(TOTAL) + "|"
    return "|" + text.ljust(TOTAL) + "|"


def fmt_pci_bus(bus):
    if not bus or bus == "N/A":
        return "N/A"
    domain, rest = bus.split(":", 1)
    return f"{domain.zfill(8)}:{rest}"


def fmt_pct(val):
    f = to_float(val)
    return "N/A" if f is None else f"{int(round(f))}%"


def fmt_temp(val):
    f = to_float(val)
    return "N/A" if f is None else f"{int(round(f))}C"


def fmt_power(used, cap):
    u, c = to_float(used), to_float(cap)
    us = f"{int(round(u))}W" if u is not None else "N/A"
    cs = f"{int(round(c))}W" if c is not None else "N/A"
    return f"{us} / {cs}"


def fmt_mem(used_b, total_b):
    u, t = to_float(used_b), to_float(total_b)
    us = f"{int(u // (1024 * 1024))}MiB" if u is not None else "N/A"
    ts = f"{int(t // (1024 * 1024))}MiB" if t is not None else "N/A"
    return f"{us} / {ts}"


def get_user(pid):
    try:
        uid = os.stat(f"/proc/{pid}").st_uid
        return pwd.getpwuid(uid).pw_name
    except (OSError, KeyError):
        return "N/A"


def get_processes():
    text = run_text("--showpids")
    procs = []
    for line in text.splitlines():
        m = re.match(r"^\s*(\d+)\s+(\S+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\S+\s*$", line)
        if m:
            pid, name, _gpus, vram, _sdma = m.groups()
            procs.append({"pid": pid, "name": name, "vram": vram})
    return procs


def main():
    allinfo = run_json("--showallinfo", "--showmeminfo", "vram")
    driver = allinfo.get("system", {}).get("Driver version", "N/A")
    ids = card_ids(allinfo)

    print(datetime.now().strftime("%a %b %d %H:%M:%S %Y"))
    print(full_border())
    print(full_row(f" ROCm-SMI    Driver Version: {driver}", align="center"))
    print(border())
    print(row3(" GPU  Name", " Bus-Id        Disp.A", " Volatile Uncorr. ECC "))
    print(row3(" Fan  Temp  Perf  Pwr:Usage/Cap", "         Memory-Usage", " GPU-Util  Compute M. "))
    print(border("="))

    for i, cid in enumerate(ids):
        info = allinfo[cid]
        idx = re.sub(r"\D", "", cid)
        name = info.get("Card Series") or info.get("Device Name") or "Unknown"
        name_w = COL1 - (3 + len(idx) + 2)
        name = (name[: name_w - 2] + "..") if len(name) > name_w else name
        bus = fmt_pci_bus(info.get("PCI Bus"))

        fan_raw = info.get("Fan speed (%)")
        fan_val = to_float(fan_raw) if fan_raw and fan_raw != "N/A" else None
        fan = fmt_pct(fan_raw) if fan_raw and fan_raw != "N/A" else "N/A"

        temp_val = to_float(info.get("Temperature (Sensor edge) (C)"))
        temp = fmt_temp(info.get("Temperature (Sensor edge) (C)"))

        perf = info.get("Performance Level") or "N/A"

        pwr_used = to_float(info.get("Average Graphics Package Power (W)"))
        pwr_cap = to_float(info.get("Max Graphics Package Power (W)"))
        pwr = fmt_power(
            info.get("Average Graphics Package Power (W)"),
            info.get("Max Graphics Package Power (W)"),
        )
        pwr_pct = (pwr_used / pwr_cap * 100) if pwr_used is not None and pwr_cap else None

        mem_used = to_float(info.get("VRAM Total Used Memory (B)"))
        mem_total = to_float(info.get("VRAM Total Memory (B)"))
        mem = fmt_mem(
            info.get("VRAM Total Used Memory (B)"), info.get("VRAM Total Memory (B)")
        )
        mem_pct = (mem_used / mem_total * 100) if mem_used is not None and mem_total else None

        gpu_util_val = to_float(info.get("GPU use (%)"))
        gpu_util = fmt_pct(info.get("GPU use (%)"))

        a1 = f"   {idx}  {name:<{name_w}}"
        b1 = f" {bus:<16} {'On':>4}"
        c1 = "                  N/A "
        print(row3(a1, b1, c1))

        fan_field = colorize(f"{fan:>3}", tier_color(fan_val))
        temp_field = colorize(f"{temp:>4}", tier_color(temp_val))
        pwr_field = colorize(f"{pwr:>14}", tier_color(pwr_pct))
        mem_field = colorize(f"{mem:>21}", tier_color(mem_pct))

        gpu_util_field = colorize(f"{gpu_util:>6}", tier_color(gpu_util_val))

        a2 = f" {fan_field}  {temp_field}  {perf:<4} {pwr_field}"
        b2 = f" {mem_field}"
        c2 = f" {gpu_util_field}  {'Default':>10} "
        print(row3(a2, b2, c2))

        if i < len(ids) - 1:
            print(border())

    print(border())
    print()

    GPU_W, PID_W, TYPE_W, USER_W, NAME_W = 5, 8, 6, 12, 20
    MEM_W = TOTAL - 2 - (GPU_W + PID_W + TYPE_W + USER_W + NAME_W) - 1

    procs = get_processes()
    print(full_border())
    print(full_row(" Processes:"))
    print(full_row(
        "  " + f"{'GPU':^{GPU_W}}" + f"{'PID':^{PID_W}}" + f"{'Type':^{TYPE_W}}"
        + f"{'User':<{USER_W}}" + f"{'Process name':<{NAME_W}}" + f"{'GPU Memory Usage':>{MEM_W}} "
    ))
    print(full_border("="))
    if not procs:
        print(full_row("  No running processes found"))
    else:
        for p in procs:
            vram_mib = int(p['vram']) // (1024 * 1024)
            user = get_user(p['pid'])
            mem_str = f"{vram_mib}MiB"
            print(full_row(
                "  " + f"{0:^{GPU_W}}" + f"{p['pid']:^{PID_W}}" + f"{'C':^{TYPE_W}}"
                + f"{user:<{USER_W}}" + f"{p['name']:<{NAME_W}}" + f"{mem_str:>{MEM_W}} "
            ))
    print(full_border())


def loop(interval):
    import io
    from contextlib import redirect_stdout

    try:
        while True:
            buf = io.StringIO()
            with redirect_stdout(buf):
                main()
            sys.stdout.write("\x1b[H" + buf.getvalue() + "\x1b[J")
            sys.stdout.flush()
            time.sleep(interval)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-n", "--interval", type=float, default=2, metavar="SECS",
        help="refresh interval in seconds when looping (default: 2)",
    )
    parser.add_argument(
        "-1", "--once", action="store_true",
        help="print once and exit instead of looping",
    )
    args = parser.parse_args()

    if args.once:
        main()
    else:
        loop(args.interval)
