# Cyber Turtle Studio `v2.7.0`

![Cyber Turtle Studio Banner](assets/hero-banner.svg)

Python and Electron studio for L-System fractals, Logo DSL graphics, and CNC pen-plotter G-Code optimization.

## What It Does

- **28 Built-In L-System Presets**: Generates Koch Snowflake, Heighway Dragon, Terdragon, Lévy C, Hilbert, Moore, Gosper Flowsnake, Sierpiński, Peano, Pythagoras Tree, Barnsley Fern, Prusinkiewicz Plants, Kolam, Crystal Lattice, and Pentaplexity fractals (`lsystem_engine.py`, `catalog.py`).
- **Bounded Logo DSL Compiler**: Supports `fd`/`bk`/`lt`/`rt`/`pu`/`pd`/`goto`/`seth`/`color`/`width`/`opacity`/`circle`/`dot`/`push`/`pop`/`begin_fill`/`end_fill`/`repeat`/`make`/`:var`/`to ... end`/`if`/`ifelse`/`stop`/`home` with safety caps (`MAX_REPEAT=10000`, `MAX_STEPS=100000`, `MAX_RECURSION_DEPTH=64`, `MAX_CIRCLE_STEPS=720`) and AST-hardened `safe_math_eval`.
- **Procedural Geometry Engines**: Builds Smith/Concentric/Diagonal/Cross-Line Truchet tilings (`1..120` grid cap), Recursive Backtracker / Wilson / Braided Mazes with BFS shortest-path solving, and parametric Spirographs (`spirograph.py`).
- **2-Opt TSP Toolpath Optimizer (`toolpath_optimizer.py`)**: Chains contiguous strokes into polylines and applies Nearest-Neighbor + 2-Opt local search to reduce pen-up rapid air travel with measured mm savings.
- **Sanitized Exporters & MCP Server**: Exports static/animated SVG (strict color regex + XML escaping), CNC G-Code (`200x200 mm` default bed, `G0`/`G1` + `M3`/`M5`), and 2x4 Unicode Braille (`U+2800..U+28FF`), plus exposes tools via `mcp_server.py`.

## Tech Stack & Structure

- **Languages & Runtimes**: Python `>=3.9` (zero external runtime dependencies, `setuptools`), Node.js + Electron (`^34.5.8` devDependency)
- **Web & Deployment**: Static `public/` assets (`cyber-turtle-engine.js`, `zoth-theme.css`) with `netlify.toml` (`publish = "public"`, Node `20.17.0`, CSP headers)

| Path | Role |
| :--- | :--- |
| `src/cyber_turtle_studio/lsystem_engine.py` | L-System rewriting engine and bounded Logo DSL interpreter |
| `src/cyber_turtle_studio/spirograph.py` | Parametric spirograph and procedural geometry engine |
| `src/cyber_turtle_studio/toolpath_optimizer.py` | Nearest-Neighbor + 2-Opt TSP pen-up travel optimizer |
| `src/cyber_turtle_studio/exporters/` | `svg_exporter.py`, `gcode_exporter.py`, and `ascii_exporter.py` |
| `src/cyber_turtle_studio/mcp_server.py` | Model Context Protocol server |
| `src/cyber_turtle_studio/cli.py` | Python CLI entrypoint |
| `server.py` | Loopback HTTP workstation (`127.0.0.1:8129`) |
| `bin/cyber-turtle.js` | Node CLI wrapper (`web`, `cli` commands) |
| `electron/main.cjs` | Electron desktop wrapper |
| `scripts/verify_ui.py` | Automated UI verification script |

## Quickstart

```bash
git clone https://github.com/1nc0gn30/cyber-turtle-studio.git
cd cyber-turtle-studio

# Start the web workstation
npm start
# or directly via Python:
python3 server.py
```

Run desktop mode, CLI, or tests:

```bash
npm install
npm run desktop
npm test
npm run test:ui
```

---

Engineered by Neal Frazier Tech ([@1nc0gn30](https://github.com/1nc0gn30)) • [NullAI Platform](https://nullai.tech)
