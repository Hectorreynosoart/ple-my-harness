import os, glob, json
from PIL import Image, ImageDraw

BG, CARD, BORDER = "#0d1117", "#161b22", "#30363d"
TEXT, MUTED, BLUE = "#e6edf3", "#8b949e", "#58a6ff"
GREEN, YELLOW, RED, PURPLE = "#3fb950", "#d29922", "#f85149", "#a371f7"

all_files = sorted([f for f in os.listdir(".") if not f.startswith(".") and os.path.isfile(f)])
py_files = [f for f in all_files if f.endswith((".py", ".ts"))]

model_api = "No encontrado en submission.yaml"
if os.path.exists("submission.yaml"):
    with open("submission.yaml", "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if "model" in line.lower() and ":" in line:
                model_api = line.strip()
                break

records = []
for pattern in ["artifacts/**/*.json", "artifacts/**/*.jsonl", "*.json", "*.jsonl"]:
    for path in glob.glob(pattern, recursive=True):
        if "package" in os.path.basename(path):
            continue
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                if path.endswith(".jsonl"):
                    for line in f:
                        line = line.strip()
                        if line:
                            obj = json.loads(line)
                            if isinstance(obj, dict):
                                records.append(obj)
                else:
                    obj = json.load(f)
                    if isinstance(obj, list):
                        records.extend([x for x in obj if isinstance(x, dict)])
                    elif isinstance(obj, dict):
                        records.append(obj)
        except Exception:
            pass

scores, costs, failures = [], [], {}
for r in records:
    s = r.get("score", r.get("final_score", r.get("dev_score")))
    c = r.get("cost", r.get("cost_usd", r.get("total_cost")))
    if isinstance(s, (int, float)): scores.append(float(s))
    if isinstance(c, (int, float)): costs.append(float(c))
    err = r.get("failure_type") or r.get("error_type") or r.get("status")
    if isinstance(err, str) and err.lower() not in ("ok", "pass", "passed", "success"):
        failures[err] = failures.get(err, 0) + 1

W, H = 980, 480
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
d.text((30, 20), "Figure 1: System Architecture (ple-my-harness)", fill=BLUE)
d.text((30, 42), f"Model config: {model_api}  |  Code files detected: {len(py_files)}", fill=MUTED)
blocks = [
    (40,  95, 230, 205, "serve.py", "WebSocket entrypoint" if "serve.py" in all_files else "missing", BLUE),
    (270, 95, 480, 205, "harness.py", "Pi agent loop & config" if "harness.py" in all_files else "missing", GREEN),
    (520, 95, 730, 205, "task-tools.ts", "Tool bridge (read/write/edit/bash)" if "task-tools.ts" in all_files else "missing", YELLOW),
    (770, 95, 940, 205, "taskbridge.py", "HTTP relay protocol" if "taskbridge.py" in all_files else "missing", PURPLE),
    (270, 260, 730, 385, "Active Local Modules Detected", ", ".join(py_files[:6]) + ("\n" + ", ".join(py_files[6:12]) if len(py_files) > 6 else ""), RED),
]
for x1, y1, x2, y2, title, sub, col in blocks:
    d.rounded_rectangle([x1, y1, x2, y2], radius=8, fill=CARD, outline=col, width=2)
    d.text((x1 + 14, y1 + 14), title, fill=TEXT)
    d.text((x1 + 14, y1 + 42), sub, fill=MUTED)
d.line([(230, 150), (270, 150)], fill=MUTED, width=2)
d.line([(480, 150), (520, 150)], fill=MUTED, width=2)
d.line([(730, 150), (770, 150)], fill=MUTED, width=2)
d.line([(375, 205), (375, 260)], fill=MUTED, width=2)
d.text((30, 440), "Generated directly from repository files in my-harness/", fill="#6e7681")
img.save("real_fig1_architecture.png")

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
d.text((30, 20), "Figure 2: Score vs. Cost (Real Evaluation Data)", fill=BLUE)
ox, oy, aw, ah = 90, 380, 820, 270
d.line([(ox, oy), (ox + aw, oy)], fill=MUTED, width=2)
d.line([(ox, oy), (ox, oy - ah)], fill=MUTED, width=2)
d.text((ox + aw // 2 - 40, oy + 20), "Cost ($ / task)", fill=TEXT)
d.text((20, oy - ah // 2), "Score", fill=TEXT)
if scores and costs:
    n = min(len(scores), len(costs))
    max_c, max_s = max(costs[:n]) or 1.0, max(1.0, max(scores[:n]))
    for i in range(n):
        px = ox + int((costs[i] / max_c) * (aw - 40)) + 20
        py = oy - int((scores[i] / max_s) * (ah - 40)) - 10
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=GREEN, outline=TEXT)
    d.text((30, 42), f"Plotted {n} real task records found in project JSON/JSONL files", fill=GREEN)
else:
    d.rounded_rectangle([200, 175, 780, 275], radius=8, fill=CARD, outline=YELLOW, width=2)
    d.text((230, 200), "No se encontraron archivos de resultados (scores/costos) en artifacts/.", fill=YELLOW)
    d.text((230, 228), "Ejecuta: uv run python eval/run.py  y vuelve a correr este script.", fill=MUTED)
img.save("real_fig2_score_vs_cost.png")

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
d.text((30, 20), "Figure 3: Failure Breakdown on PLE Dev Tasks (Real Data)", fill=BLUE)
if failures:
    d.text((30, 42), f"Total failure categories detected: {len(failures)}", fill=GREEN)
    max_v, y = max(failures.values()), 100
    for label, count in list(failures.items())[:8]:
        d.text((30, y + 6), str(label)[:28], fill=TEXT)
        bw = int((count / max_v) * 560)
        d.rounded_rectangle([270, y, 270 + bw, y + 28], radius=5, fill=RED)
        d.text((280 + bw, y + 6), f"{count}", fill=MUTED)
        y += 40
else:
    d.rounded_rectangle([180, 175, 800, 275], radius=8, fill=CARD, outline=YELLOW, width=2)
    d.text((210, 200), "No se encontraron registros de fallos en artifacts/.", fill=YELLOW)
    d.text((210, 228), "Cuando tengas tus logs en artifacts/, este script graficara cada categoria.", fill=MUTED)
img.save("real_fig3_failure_breakdown.png")
print(f"OK -> real_fig1, real_fig2, real_fig3 | registros leidos: {len(records)}")
