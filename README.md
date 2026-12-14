<div align="center">

# Cyber Turtle Studio `v2.7.0`

L-System fractal engine, bounded Logo DSL compiler, CNC pen-plotter toolpath optimizer, and Model Context Protocol server.

[![version](https://img.shields.io/badge/version-2.7.0-blue?style=flat-square)](package.json)
[![python](https://img.shields.io/badge/python-%3E%3D3.9-blue?style=flat-square)](pyproject.toml)
[![license](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)
[![node](https://img.shields.io/badge/node-20.17.0-blue?style=flat-square)](netlify.toml)

![Cyber Turtle Studio Banner](assets/hero-banner.svg)

| 28 catalog presets | 9 MCP tools (stdio) | 14 CLI commands | `127.0.0.1:8129` default serve |
| :---: | :---: | :---: | :---: |

</div>

## 30-Second Quickstart

```bash
git clone https://github.com/1nc0gn30/cyber-turtle-studio.git
cd cyber-turtle-studio

# Start the web workstation (http://127.0.0.1:8129)
npm start
# or directly via Python:
python3 server.py
```

Desktop, CLI, and tests:

```bash
npm install
npm run desktop          # Electron wrapper (electron/main.cjs)
npm test                 # pytest tests/
npm run test:ui          # python3 scripts/verify_ui.py
```

Render one fractal in under 30 seconds:

```bash
python3 -m cyber_turtle_studio.cli generate koch_snowflake -o art.svg
python3 -m cyber_turtle_studio.cli ascii dragon_curve
```

## What It Does

- **28 Built-In L-System Presets**: Generates Koch Snowflake, Heighway Dragon, Terdragon, Lévy C, Hilbert, Moore, Gosper Flowsnake, Sierpiński, Peano, Pythagoras Tree, Barnsley Fern, Prusinkiewicz Plants, Kolam, Crystal Lattice, and Pentaplexity fractals (`lsystem_engine.py`, `catalog.py`).
- **Bounded Logo DSL Compiler**: Supports `fd`/`bk`/`lt`/`rt`/`pu`/`pd`/`goto`/`seth`/`color`/`width`/`opacity`/`circle`/`dot`/`push`/`pop`/`begin_fill`/`end_fill`/`repeat`/`make`/`:var`/`to ... end`/`if`/`ifelse`/`stop`/`home` with safety caps (`MAX_REPEAT=10000`, `MAX_STEPS=100000`, `MAX_RECURSION_DEPTH=64`, `MAX_CIRCLE_STEPS=720`) and AST-hardened `safe_math_eval`.
- **Procedural Geometry Engines**: Builds Smith/Concentric/Diagonal/Cross-Line Truchet tilings (`1..120` grid cap), Recursive Backtracker / Wilson / Braided Mazes with BFS shortest-path solving, and parametric Spirographs (`spirograph.py`).
- **2-Opt TSP Toolpath Optimizer (`toolpath_optimizer.py`)**: Chains contiguous strokes into polylines and applies Nearest-Neighbor + 2-Opt local search to reduce pen-up rapid air travel with measured mm savings.
- **Sanitized Exporters & MCP Server**: Exports static/animated SVG (strict color regex + XML escaping), CNC G-Code (configurable bed, CLI defaults `210x297 mm`, `G0`/`G1` + `M3`/`M5`), and 2x4 Unicode Braille (`U+2800..U+28FF`), plus exposes 9 tools via `mcp_server.py` over stdio.
- **Web UI**: Loopback workstation (`server.py`, defaults `127.0.0.1:8129`) with a front end that follows Google Material 3 tokens (`public/zoth-theme.css`).

```mermaid
flowchart LR
    A[Logo DSL / L-System grammar] --> B[Turtle + L-System engines]
    B --> C[Catalog: 28 presets]
    B --> D[Truchet / Maze / Spirograph]
    C --> E[SVG / G-Code / Braille exporters]
    D --> E
    E --> F[2-Opt toolpath optimizer]
    E --> G[Web UI :8129]
    E --> H[MCP server: 9 tools]
```

## CLI & API

| Command | Form | Notes |
| :--- | :--- | :--- |
| `logo` | `cyber-turtle-studio logo "repeat 4 [ fd 50 rt 90 ]" -o out.svg` | Formats: `svg`, `gcode`, `ascii`, `json` |
| `lsystem` | `cyber-turtle-studio lsystem dragon_curve -i 4 -o d.svg` | Custom: `--rules 'F=F+F-F' --angle 60 --step-size 10` |
| `generate` | `cyber-turtle-studio generate koch_snowflake -o art.svg` | `--iterations` / `--scale` overrides |
| `presets` | `cyber-turtle-studio presets --detail` | Filter: `--category`, `--tag`, `--difficulty`; `--json` |
| `gcode` | `cyber-turtle-studio gcode koch_snowflake -o art.gcode` | `--feed 1200 --travel-feed 3000 --z-up 5 --z-down 0 --laser` |
| `ascii` | `cyber-turtle-studio ascii dragon_curve -m braille` | Grid: `-w 60 -H 30` |
| `serve` | `cyber-turtle-studio serve -p 8129 -H 127.0.0.1` | Same defaults as `python3 server.py`; `--browser` |
| `mcp` | `cyber-turtle-studio mcp` | Model Context Protocol server over stdio |
| `optimize` | `cyber-turtle-studio optimize --preset koch_snowflake --json` | Aliases: `toolpath`, `tsp`; `--svg` comparison output |
| `truchet` | `cyber-turtle-studio truchet -r 10 -c 10 --style arcs` | Styles: `arcs`, `diagonal`, `concentric_arcs`, `cross_line` |
| `maze` | `cyber-turtle-studio maze -r 15 -c 15 --solve` | Algos: `recursive_backtracker`, `wilson`, `braided` |
| `diagnostics` | `cyber-turtle-studio diagnostics` | Aliases: `platform`, `doctor`; `--json` |
| `status` / `test` | `cyber-turtle-studio status --json` | Service summary / self-verification runner |

Entry points: `cyber-turtle` and `cyber-turtle-studio` (installed scripts), `node bin/cyber-turtle.js <args>` (`web` serves the UI, `--gui`/`--app`/`--desktop` opens Electron), `python3 -m cyber_turtle_studio.cli <args>`.

HTTP routes (`src/cyber_turtle_studio/ui_server.py`): `GET /`, `/api/presets`, `/api/catalog`, `/health`, `/api/health`, `/api/stats`, `/api/diagnostics`, `/api/mcp/config`, `/api/truchet`, `/api/maze`, `/api/spirograph`; `POST /api/execute-logo`, `/api/generate-lsystem`, `/api/generate-preset`, `/api/export-svg`, `/api/export-gcode`, `/api/export-ascii`, `/api/optimize-toolpath`, `/api/truchet`, `/api/maze`, `/api/spirograph`.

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

<details>
<summary>Repository tree</summary>

```
cyber-turtle-studio/
├── assets/hero-banner.svg
├── bin/cyber-turtle.js
├── electron/main.cjs
├── public/                 # index.html, cyber-turtle-engine.js, zoth-theme.css
├── scripts/verify_ui.py
├── server.py               # 127.0.0.1:8129
├── src/cyber_turtle_studio/
│   ├── catalog.py
│   ├── cli.py
│   ├── compat.py
│   ├── exporters/
│   ├── lsystem_engine.py
│   ├── mcp_server.py
│   ├── models.py
│   ├── spirograph.py
│   ├── toolpath_optimizer.py
│   ├── truchet_maze.py
│   ├── turtle_engine.py
│   └── ui_server.py
└── tests/
```

</details>

---

License: MIT — see [LICENSE](LICENSE).

Engineered by Neal Frazier Tech ([@1nc0gn30](https://github.com/1nc0gn30)) • [NullAI Platform](https://nullai.tech)
