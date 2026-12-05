#!/data/data/com.termux/files/usr/bin/python
"""
Live sensor dashboard for Termux (Galaxy A33 5G, LineageOS).
Needs: pkg install python termux-api   +   the Termux:API app.

Shows accelerometer, tilt, gyroscope, compass, light, proximity and battery.
Shake the phone -> it vibrates. Cover the top of the screen -> proximity reacts.
Ctrl+C to quit.
"""
import json
import math
import subprocess
import sys
import time

SENSORS = "accel,gyro,magnet,light,prox"   # partial names are fine
DELAY_MS = 150
SHAKE_G = 1.8          # g-force that counts as a shake
BATTERY_EVERY = 10     # seconds between battery reads

def bar(value, maximum, width=30):
    value = max(0.0, min(value, maximum))
    filled = int(round(value / maximum * width)) if maximum else 0
    return "#" * filled + "-" * (width - filled)

def find(readings, *keys):
    """Return the values list of the first sensor whose name contains any key."""
    for name, data in readings.items():
        low = name.lower()
        if any(k in low for k in keys):
            return data.get("values", [])
    return None

def battery():
    try:
        out = subprocess.run(["termux-battery-status"], capture_output=True,
                             text=True, timeout=5).stdout
        return json.loads(out)
    except Exception:
        return {}

def stream():
    """Yield one dict of sensor readings per update from termux-sensor."""
    proc = subprocess.Popen(
        ["termux-sensor", "-s", SENSORS, "-d", str(DELAY_MS)],
        stdout=subprocess.PIPE, text=True, bufsize=1)
    decoder = json.JSONDecoder()
    buf = ""
    try:
        for line in proc.stdout:
            buf += line
            while True:
                buf = buf.lstrip()
                if not buf:
                    break
                try:
                    obj, end = decoder.raw_decode(buf)
                except json.JSONDecodeError:
                    break          # wait for more lines
                buf = buf[end:]
                if isinstance(obj, dict) and obj:
                    yield obj
    finally:
        proc.terminate()
        subprocess.run(["termux-sensor", "-c"], capture_output=True)

def main():
    state = {}
    batt, last_batt, last_shake, shakes = battery(), time.time(), 0.0, 0

    for update in stream():
        state.update(update)
        now = time.time()

        if now - last_batt > BATTERY_EVERY:
            batt, last_batt = battery(), now

        lines = ["\033[H\033[2J  GALAXY A33 SENSOR DASHBOARD   (Ctrl+C to quit)", ""]

        acc = find(state, "accel")
        if acc and len(acc) >= 3:
            x, y, z = acc[:3]
            g = math.sqrt(x * x + y * y + z * z) / 9.81
            pitch = math.degrees(math.atan2(-x, math.sqrt(y * y + z * z)))
            roll = math.degrees(math.atan2(y, z))
            if g > SHAKE_G and now - last_shake > 1:
                shakes += 1
                last_shake = now
                subprocess.Popen(["termux-vibrate", "-d", "120", "-f"],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            lines += [
                "  ACCELEROMETER (m/s^2)",
                f"    x {x:7.2f}  y {y:7.2f}  z {z:7.2f}",
                f"    g-force {g:4.2f}  [{bar(g, 3)}]",
                f"    tilt  pitch {pitch:6.1f} deg   roll {roll:6.1f} deg",
                f"    shakes detected: {shakes}" + ("   *** SHAKE! ***" if now - last_shake < 0.6 else ""),
                "",
            ]

        gyro = find(state, "gyro")
        if gyro and len(gyro) >= 3:
            spin = math.degrees(math.sqrt(sum(v * v for v in gyro[:3])))
            lines += ["  GYROSCOPE",
                      f"    rotation {spin:6.0f} deg/s  [{bar(spin, 360)}]", ""]

        mag = find(state, "magnet")
        if mag and len(mag) >= 2:
            heading = (math.degrees(math.atan2(mag[1], mag[0])) + 360) % 360
            points = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
            lines += ["  COMPASS (hold the phone flat)",
                      f"    heading {heading:5.0f} deg  {points[int((heading + 22.5) // 45) % 8]}", ""]

        light = find(state, "light")
        if light:
            lux = light[0]
            lines += ["  LIGHT",
                      f"    {lux:8.0f} lux  [{bar(math.log10(lux + 1), 4)}]", ""]

        prox = find(state, "prox")
        if prox:
            near = prox[0] < 1
            lines += ["  PROXIMITY",
                      "    " + ("NEAR - something is covering the sensor" if near else f"far ({prox[0]:.0f})"), ""]

        if batt:
            lines += ["  BATTERY",
                      f"    {batt.get('percentage', '?')}%  {batt.get('status', '')}  "
                      f"{batt.get('temperature', 0):.1f} C  {batt.get('health', '')}"]

        sys.stdout.write("\n".join(lines) + "\n")
        sys.stdout.flush()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        subprocess.run(["termux-sensor", "-c"], capture_output=True)
        print("\033[0m\nBye.")
    except FileNotFoundError:
        print("termux-api is missing. Run: pkg install termux-api  (and install the Termux:API app)")
