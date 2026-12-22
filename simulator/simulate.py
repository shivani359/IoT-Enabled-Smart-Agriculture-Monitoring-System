"""Simulates 48 h of a smart farm node (no hardware needed)."""
import csv, math, random
from datetime import datetime, timedelta
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent.parent / "output"
ON_BELOW, OFF_ABOVE = 35, 60          # soil moisture %, hysteresis
STEP_MIN = 10

def simulate(hours=48, seed=42):
    random.seed(seed)
    start, soil, pump, rows = datetime(2026, 1, 1), 48.0, False, []
    for i in range(hours * 60 // STEP_MIN):
        now = start + timedelta(minutes=i * STEP_MIN)
        h = now.hour + now.minute / 60
        sun = max(0.0, math.sin(math.pi * (h - 6) / 12))
        temp = 24 + 8 * math.sin(math.pi * (h - 9) / 12) + random.uniform(-.5, .5)
        hum = 65 - 1.8 * (temp - 24) + random.uniform(-2, 2)
        light = max(0.0, 100 * sun + random.uniform(-3, 3))
        soil += 4.0 if pump else -(0.25 + 0.7 * sun)
        soil = max(0, min(100, soil + random.uniform(-.2, .2)))
        if soil < ON_BELOW: pump = True
        elif soil > OFF_ABOVE: pump = False
        rows.append(dict(time=now, temp=round(temp, 1), humidity=round(hum, 1),
                         light=round(light), soil=round(soil, 1), pump=int(pump)))
    return rows

def main():
    OUT.mkdir(exist_ok=True)
    rows = simulate()
    with open(OUT / "sensor_log.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0]); w.writeheader(); w.writerows(rows)

    t = [r["time"] for r in rows]
    col = lambda k: [r[k] for r in rows]
    cycles = sum(1 for a, b in zip(rows, rows[1:]) if b["pump"] > a["pump"])
    minutes = sum(col("pump")) * STEP_MIN

    fig, ax = plt.subplots(4, 1, figsize=(11, 10), sharex=True)
    ax[0].plot(t, col("soil"), color="saddlebrown")
    for y, c, n in [(ON_BELOW, "red", "Pump ON"), (OFF_ABOVE, "green", "Pump OFF")]:
        ax[0].axhline(y, ls="--", color=c, label=n)
    ax[0].set_ylabel("Soil moisture %"); ax[0].legend(loc="upper right")
    ax[1].plot(t, col("temp"), label="Temp °C"); ax[1].plot(t, col("humidity"), label="Humidity %")
    ax[1].legend(loc="upper right")
    ax[2].plot(t, col("light"), color="orange"); ax[2].set_ylabel("Light %")
    ax[3].fill_between(t, col("pump"), step="post"); ax[3].set_ylabel("Pump"); ax[3].set_yticks([0, 1], ["OFF", "ON"])
    fig.suptitle(f"Smart Agriculture Dashboard (SIMULATED, 48 h) | {cycles} pump cycles, {minutes} min ON")
    fig.autofmt_xdate(); fig.tight_layout()
    fig.savefig(OUT / "dashboard.png", dpi=120)

    lines, prev = [], 0
    for r in rows:
        if r["pump"] != prev:
            lines.append(f"{r['time']:%d %b %H:%M} | soil {r['soil']:5.1f}% | temp {r['temp']}C | PUMP {'ON' if r['pump'] else 'OFF'}")
            prev = r["pump"]
    lines.append(f"SUMMARY: {cycles} irrigation cycles, pump ON {minutes} min in 48 h (simulated)")
    text = "\n".join(lines)
    (OUT / "console_output.txt").write_text(text + "\n")
    print(text)

if __name__ == "__main__":
    main()
