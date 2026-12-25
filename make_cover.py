from PIL import Image, ImageDraw, ImageFont

W, H = 560, 280
img = Image.new("RGB", (W, H), "#0d1117")
draw = ImageDraw.Draw(img)

# Título
draw.text((22, 16), "ple-my-harness  |  PLE Stage 1", fill="#58a6ff")
draw.text((22, 34), "Pi Coding Agent + Verification & Safety Gating", fill="#8b949e")

# Cajas (x1, y1, x2, y2, título, subtítulo, color borde)
boxes = [
    (20,  70, 145, 130, "serve.py", "WebSocket\nentrypoint", "#388bfd"),
    (175, 70, 315, 130, "harness.py", "Pi loop, config\n& retries", "#3fb950"),
    (345, 70, 540, 130, "task-tools.ts", "read / write / edit / bash\nvia HTTP relay", "#d29922"),
    (175, 165, 315, 225, "taskbridge.py", "Serve protocol\n& local relay", "#a371f7"),
    (345, 165, 540, 225, "safety_gate.py", "signal_coherence_filter.py\ncoherence_applied_math.py", "#f85149"),
]

for x1, y1, x2, y2, title, sub, color in boxes:
    draw.rounded_rectangle([x1, y1, x2, y2], radius=8, fill="#161b22", outline=color, width=2)
    draw.text((x1 + 10, y1 + 10), title, fill="#e6edf3")
    draw.text((x1 + 10, y1 + 28), sub, fill="#8b949e")

# Flechas horizontales / verticales
draw.line([(145, 100), (175, 100)], fill="#8b949e", width=2)
draw.line([(315, 100), (345, 100)], fill="#8b949e", width=2)
draw.line([(245, 130), (245, 165)], fill="#8b949e", width=2)
draw.line([(315, 195), (345, 195)], fill="#8b949e", width=2)

# Pie
draw.text((22, 248), "Commit: 438e746  |  MIT License  |  github.com/Hectorreynosoart/ple-my-harness", fill="#6e7681")

img.save("cover_560x280.png")
print("OK -> cover_560x280.png")
