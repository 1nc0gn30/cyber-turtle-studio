# Cyber Turtle Studio `v2.6.0`

![Cyber Turtle Studio Banner](assets/hero-banner.svg)

**Zero-egress L-System fractal synthesizer, bounded Logo DSL interpreter, Truchet/BFS Maze/Spirograph engine, Nearest-Neighbor + 2-Opt TSP air-travel optimizer, and CNC pen-plotter G-Code / SVG / 2×4 Unicode Braille workstation.**

100% Free & Open Access — zero paywalls, zero runtime Python dependencies, zero external network egress.

---

## What It Does

- **28 Built-In L-System Presets**: Koch Snowflake & Anti-Snowflake, Heighway Dragon, Terdragon, Lévy C, Hilbert, Moore, Gosper Flowsnake, Sierpiński Triangle/Carpet/Arrowhead, Peano, **Pythagoras Tree (`0`/`1` draw support)**, Barnsley Fern, Prusinkiewicz Plants, Kolam Sacred Tiles, Crystal Lattice, and Pentaplexity.
- **Bounded Logo DSL Compiler**: Full support for `fd`/`bk`/`lt`/`rt`/`pu`/`pd`/`goto`/`seth`/`color`/`width`/`opacity`/`circle`/`dot`/`push`/`pop`/`begin_fill`/`end_fill`/`repeat`/`make`/`:var`/`to ... end`/`if`/`ifelse`/`stop`/`home` with deterministic safety caps (`MAX_REPEAT=10000`, `MAX_STEPS=100000`, `MAX_RECURSION_DEPTH=64`, `MAX_CIRCLE_STEPS=720`) and AST-hardened `safe_math_eval`.
- **Procedural Geometry Engines**: Smith/Concentric/Diagonal/Cross-Line Truchet tilings (`1..120` grid cap), Recursive Backtracker / Wilson / Braided Mazes with BFS shortest-path solver, and parametric Spirographs.
- **2-Opt TSP Toolpath Optimizer**: Chains contiguous strokes into polylines and runs Nearest-Neighbor + 2-Opt local search to minimize non-drawing pen-up air travel, with dashed rapid-travel overlay and measured mm savings.
- **Sanitized Multi-Format Exporters**:
  - **SVG (Static & Animated)**: Strict color allowlist regex + XML attribute escaping (neutralizes `<script>` attribute XSS) and safe empty-AST rendering.
  - **CNC G-Code**: Auto-fits to a configurable mm work bed (default `200×200 mm`) with strict pen-up `G0` rapid gating vs pen-down `G1` draw moves (plus `M3`/`M5` laser mode).
  - **2×4 Unicode Braille (`U+2800..U+28FF`)**: Bresenham sub-pixel vector rasterization in both CLI/TUI and browser.

---

## How It Works

1. **Loopback Python 3 Stdlib Server (`127.0.0.1:8129`)**:
   - Launch with `python3 server.py --port 8129` or `cyber-turtle-studio serve --port 8129`.
   - Hardened against DNS rebinding (`Host` allowlist → `403` JSON), cross-port CORS (`Origin` pinned to active `:8129` and Studio `:3000` only → `403` JSON), path traversal & directory listing (`403` JSON), oversized payloads (`1 MiB` → `413` JSON), and malformed queries (`400` JSON).
   - Emits `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, and strict zero-egress loopback `Content-Security-Policy` on every response.
2. **Client-Side JS Parity (`public/cyber-turtle-engine.js`)**:
   - Automatically connects to `:8129/api/*` when running locally and seamlessly falls back to the deterministic zero-dependency client engine on static deployments (e.g., Netlify).
   - Dual-theme Editorial Ivory Light Mode and Obsidian Gold Dark Mode with Studio `?embed=1&theme=` + `postMessage` sync.

---

## ZothOS CLI, TUI & MCP Commands

### CLI & Braille TUI

```bash
# Check status and capabilities (JSON)
cyber-turtle-studio --status --json

# Launch local hardened workstation on http://127.0.0.1:8129
cyber-turtle-studio serve --port 8129
# or directly from repository checkout:
python3 server.py --port 8129

# Execute Logo DSL or L-System preset and export SVG / G-Code / Braille
cyber-turtle-studio logo "repeat 12 [ circle 50 rt 30 ]" -o flower.svg
cyber-turtle-studio generate koch_snowflake -f gcode -o koch.gcode
cyber-turtle-studio optimize -p sierpinski_triangle --json
cyber-turtle-studio truchet -r 8 -c 8 --style arcs -o truchet.svg
cyber-turtle-studio maze -r 12 -c 12 --solve --ascii

# Launch real Unicode U+2800 Braille Fractal & :8129 Health TUI
cyber-turtle-studio-tui --once
cyber-turtle-studio-tui --preset dragon_curve --json

# Run built-in self-verification suite
cyber-turtle-studio test
```

### MCP Server (`stdio`, JSON-RPC 2.0)

Start the Model Context Protocol server with `cyber-turtle-studio mcp`. File exports via `output_path` are sandboxed to `CYBER_TURTLE_EXPORT_DIR` (default: system temp `cyber-turtle-exports`).

| MCP Tool | Purpose |
| :--- | :--- |
| `turtle_execute_logo` | Execute bounded Logo DSL script → AST stats, sanitized SVG, G-Code, Braille |
| `turtle_generate_lsystem` | Expand and render custom L-System grammars (`0..14` iterations, `250k` symbol cap) |
| `turtle_export_svg` | Render preset or Logo script to static/animated XSS-sanitized SVG |
| `turtle_export_gcode` | Export auto-fit pen-up gated CNC G-Code (Z-axis or `M3`/`M5` laser) |
| `turtle_presets` | Query all 28 built-in presets by category, tag, or difficulty |
| `turtle_diagnostics` | Report multi-OS runtime, Unicode/ANSI capabilities, and sandboxed export root |
| `turtle_optimize_toolpath` | Solve 2-Opt TSP air-travel minimization and return comparison SVG + metrics |
| `turtle_generate_truchet` | Generate bounded (`1..120`) Truchet tiling vector geometry |
| `turtle_generate_maze` | Generate bounded (`1..120`) algorithmic mazes with optional BFS solution |

---

## Testing

```bash
PYTHONPATH=src pytest -q
PYTHONPATH=src python3 -m cyber_turtle_studio.cli test
node --test tests/test_frontend_engine.mjs
```

---

## Support & Attribution

100% Free & Open Access (MIT License). Optional community support:
- **Buy Us a Coffee**: https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X
- **Solana Tip**: `GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK`

Engineered by Neal Frazier Tech (@1nc0gn30) • NullAI Platform  
https://github.com/1nc0gn30/cyber-turtle-studio • https://nullai.tech
