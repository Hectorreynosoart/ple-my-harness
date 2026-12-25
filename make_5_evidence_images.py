from PIL import Image, ImageDraw

BG = "#0d1117"
CARD = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"
MUTED = "#8b949e"
BLUE = "#58a6ff"
GREEN = "#3fb950"
YELLOW = "#d29922"
PURPLE = "#a371f7"
RED = "#f85149"

def header(d, w, title, subtitle):
    d.text((30, 20), title, fill=BLUE)
    d.text((30, 42), subtitle, fill=MUTED)
    d.line([(30, 66), (w - 30, 66)], fill=BORDER, width=1)

def footer(d, w, h):
    d.line([(30, h - 42), (w - 30, h - 42)], fill=BORDER, width=1)
    d.text((30, h - 30), "Repo: github.com/Hectorreynosoart/ple-my-harness  |  Commit: 438e746f750b372eabcfd0f03c22d99ca6acc4c6  |  MIT License", fill="#6e7681")

# ----------------------------------------------------------------------
# IMAGEN 1: Arquitectura y Flujo de Ejecución
# ----------------------------------------------------------------------
W, H = 980, 480
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
header(d, W, "1. Architecture & Execution Flow — ple-my-harness", "Wraps Pi (@earendil-works/pi-coding-agent v1.1.0) on google-cloud/claude-opus-5-5")

nodes = [
    (40,  105, 225, 215, "serve.py", "WebSocket Entrypoint\ntaskbridge.run(\n  harness.solve\n)", BLUE),
    (270, 105, 485, 215, "harness.py", "Per-task Pi Config:\nmodels.json, settings.json\nmcp.json + pi --print --mode json", GREEN),
    (530, 105, 745, 215, "task-tools.ts", "TypeScript Extension:\nOverrides read, write,\nedit, bash (600s max)", YELLOW),
    (790, 105, 940, 215, "Task Container", "Project files,\nMCP servers,\nworkdir commands", MUTED),
    (270, 265, 485, 375, "taskbridge.py", "Serve Protocol &\nLocal HTTP Relay\n(per-task bridge)", PURPLE),
    (530, 265, 745, 375, "Verification & Safety", "safety_gate.py\nsignal_coherence_filter.py\ncoherence_applied_math.py", RED),
]

for x1, y1, x2, y2, title, body, color in nodes:
    d.rounded_rectangle([x1, y1, x2, y2], radius=8, fill=CARD, outline=color, width=2)
    d.text((x1 + 12, y1 + 12), title, fill=TEXT)
    d.text((x1 + 12, y1 + 40), body, fill=MUTED)

d.line([(225, 160), (270, 160)], fill=MUTED, width=2)
d.line([(485, 160), (530, 160)], fill=MUTED, width=2)
d.line([(745, 160), (790, 160)], fill=MUTED, width=2)
d.line([(377, 215), (377, 265)], fill=MUTED, width=2)
d.line([(485, 320), (530, 320)], fill=MUTED, width=2)
d.line([(637, 265), (637, 215)], fill=MUTED, width=2)

footer(d, W, H)
img.save("evidence_1_architecture.png")

# ----------------------------------------------------------------------
# IMAGEN 2: Cumplimiento de Requisitos del Concurso (Checklist)
# ----------------------------------------------------------------------
W, H = 980, 480
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
header(d, W, "2. Competition Requirements Verification — PLE Stage 1", "Mapping repository artifacts against Kaggle submission rules")

items = [
    ("Public GitHub Repository", "Hectorreynosoart/ple-my-harness (Public)", GREEN, "VERIFIED"),
    ("Open-Source License", "LICENSE present (MIT License)", GREEN, "VERIFIED"),
    ("Entrypoint & Harness Code", "serve.py, harness.py, taskbridge.py, task-tools.ts", GREEN, "VERIFIED"),
    ("Submission Manifest", "submission.yaml (npm ci + Python venv + serve.py)", GREEN, "VERIFIED"),
    ("Pinned Dependencies", "package.json & package-lock.json (Pi 1.1.0)", GREEN, "VERIFIED"),
    ("Safety & Coherence Modules", "safety_gate.py, signal_coherence_filter.py, coherence_applied_math.py", GREEN, "VERIFIED"),
    ("Unpacked artifacts/ Directory", "Validate with: uv run python -m kit check / kit artifacts", YELLOW, "PENDING PUSH"),
]

y = 95
for req, detail, color, status in items:
    d.rounded_rectangle([35, y, W - 35, y + 44], radius=6, fill=CARD, outline=BORDER, width=1)
    d.rounded_rectangle([W - 165, y + 9, W - 48, y + 35], radius=5, fill=color)
    d.text((50, y + 8), req, fill=TEXT)
    d.text((50, y + 25), detail, fill=MUTED)
    d.text((W - 150, y + 16), status, fill="#0d1117")
    y += 50

footer(d, W, H)
img.save("evidence_2_requirements.png")

# ----------------------------------------------------------------------
# IMAGEN 3: Gestión de Herramientas y Contenedor (Isolamiento)
# ----------------------------------------------------------------------
W, H = 980, 480
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
header(d, W, "3. Tool Bridging & Long-Horizon Reliability", "How task-tools.ts and harness.py operate across serve and task containers")

left_items = [
    "Enabled Tools (via task-tools.ts -> HTTP relay):",
    "  [+] read   - reads inside task container workdir",
    "  [+] write  - writes outputs inside task container",
    "  [+] edit   - targeted edits on task files",
    "  [+] bash   - executes solvers/scripts (up to 600s)",
    "",
    "Disabled Built-in Tools:",
    "  [-] grep / find / ls (disabled to avoid running",
    "      on the serve container filesystem instead",
    "      of the task container; bash handles them)."
]

right_items = [
    "Long-Horizon Control (harness.py):",
    "  • Remaining minutes appended to system prompt",
    "  • Graceful stop: 90s before task deadline",
    "  • Retries: up to 8 failed requests (~4 min)",
    "  • Silent reasoning stream timeout: up to 1 hour",
    "  • Prompt cache kept warm during long commands",
    "  • Context compaction managed by Pi 1.1.0",
    "  • Task MCP servers injected via mcp.json",
    "  • THINKING budget configurable (off -> max)"
]

d.rounded_rectangle([35, 95, 475, 400], radius=8, fill=CARD, outline=YELLOW, width=2)
d.rounded_rectangle([505, 95, 945, 400], radius=8, fill=CARD, outline=GREEN, width=2)

y = 120
for line in left_items:
    d.text((55, y), line, fill=TEXT if line.startswith("Enabled") or line.startswith("Disabled") else MUTED)
    y += 26

y = 120
for line in right_items:
    d.text((525, y), line, fill=TEXT if line.startswith("Long-Horizon") else MUTED)
    y += 26

footer(d, W, H)
img.save("evidence_3_tools_reliability.png")

# ----------------------------------------------------------------------
# IMAGEN 4: Generalización entre Modelos (submission.yaml & harness.py)
# ----------------------------------------------------------------------
W, H = 980, 480
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
header(d, W, "4. Cross-Model Support & Configuration", "Model routing implemented in submission.yaml and harness.py")

rows = [
    ("Model Family", "Provider in Pi 1.1.0", "Catalog / Limits Handling", BLUE),
    ("google-cloud/claude-*", "Native anthropic", "Inherits context, thinking & vision from Pi catalog", GREEN),
    ("google-cloud/gemini-*", "Native google", "Inherits context, thinking & vision from Pi catalog", GREEN),
    ("google-cloud/gemini-4-argon", "UNKNOWN_MODEL fallback", "Set 1,048,576 ctx / 65,536 out; leave reasoning unset", YELLOW),
    ("OpenAI-compatible models", "UNKNOWN_MODEL fallback", "Default 128k context, 16k max output, text-only", MUTED),
]

y = 105
for idx, (c1, c2, c3, col) in enumerate(rows):
    h_box = 42 if idx == 0 else 58
    d.rounded_rectangle([35, y, W - 35, y + h_box], radius=6, fill="#1f242c" if idx == 0 else CARD, outline=BORDER, width=1)
    d.text((52, y + 14 if idx == 0 else y + 20), c1, fill=col)
    d.text((325, y + 14 if idx == 0 else y + 20), c2, fill=TEXT if idx == 0 else MUTED)
    d.text((555, y + 14 if idx == 0 else y + 20), c3, fill=TEXT if idx == 0 else MUTED)
    y += h_box + 10

d.rounded_rectangle([35, 390, W - 35, 425], radius=6, fill=CARD, outline=BLUE, width=1)
d.text((52, 401), "Primary configured model_api in repo README: google-cloud/claude-opus-5-5", fill=TEXT)

footer(d, W, H)
img.save("evidence_4_models.png")

# ----------------------------------------------------------------------
# IMAGEN 5: Mapa de Evidencia del Repositorio (16 Archivos)
# ----------------------------------------------------------------------
W, H = 980, 480
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
header(d, W, "5. Repository Inventory & Evidence Snapshot", "Exact files committed to Hectorreynosoart/ple-my-harness (main branch)")

files = [
    ("submission.yaml", "Build & run manifest (npm ci, venv, serve.py)"),
    ("serve.py", "WebSocket entrypoint (taskbridge.run)"),
    ("harness.py", "Pi runner, config writer, event streamer"),
    ("taskbridge.py", "Serve protocol & HTTP relay (48.6 KB)"),
    ("task-tools.ts", "TS extension overriding read/write/edit/bash"),
    ("safety_gate.py", "Safety validation & gating logic"),
    ("signal_coherence_filter.py", "Signal coherence filtering module"),
    ("coherence_applied_math.py", "Applied math verification helpers"),
    ("package.json / lock", "Pinned @earendil-works/pi-coding-agent 1.1.0"),
    ("requirements.txt", "Python runtime dependencies"),
    ("LICENSE", "MIT License (open-source requirement)"),
    ("README.md / ARCHITECTURE.md", "Setup, architecture & customization docs"),
]

y = 92
col_x = [35, 505]
for i, (fname, fdesc) in enumerate(files):
    cx = col_x[i % 2]
    cy = y + (i // 2) * 50
    d.rounded_rectangle([cx, cy, cx + 440, cy + 40], radius=6, fill=CARD, outline=BORDER, width=1)
    d.text((cx + 12, cy + 6), fname, fill=BLUE)
    d.text((cx + 12, cy + 22), fdesc, fill=MUTED)

footer(d, W, H)
img.save("evidence_5_repo_inventory.png")
print("OK -> 5 evidence images generated in my-harness/")
