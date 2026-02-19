# Temporary Pet Resistant Flyscreen Generator

This project is a parametric CAD generator built with [`build123d`](https://github.com/gumyr/build123d) for creating custom, cheap, pet resistant flyscreen panels and their associated mounting hardware. It automates the process of tiling a large window area with smaller, 3D-printable panels and generates the necessary connectors and joiners to secure them into an existing window frame.

![OCP Preview of Panels](media/ocp-viewer-panel.png)

## Quickstart

To get set up, have [uv](https://docs.astral.sh/uv/) installed and then:

```console
uv sync
uv run python -m ocp_vscode # For interactively viewing the result at http://127.0.0.1:3939/viewer
uv run main.py
```

You'll shortly see a preview of the flyscreen assembly. Additionally, a STEP file will be saved into the root folder, named with the dimensions, ready to import into your slicer.

## Decorations

The scripts just build the panel and connector geometry, already split up into 3D print sized pieces.

An earlier version attempted to add decorations to the panels - but it turns out this was much easier to accomplish in the slicer, and given that each panel is the same, you're only prepping it once. So ultimately we decided to leave it out of the code! See [applying patterns](#applying-patterns) below for how to do this.

## 3D Printing

The intent is for these to be printed in PETG using a 0.8mm nozzle. This has been chosen for both speed and strength. The geometry is calculated based on 0.8mm widths and 0.4mm layer heights, and outputs as exact multiples of this to match.

The flyscreen panels are 4 layers high. It's intended that you pause the print after 2 layers, lay over a small section of flyscreen, and then resume printing. This embeds the flyscreen into the print - it's rather stronger than I anticipated, and some very cheap fibreglass flyscreen works great for this.

## Project Overview

The system takes window frame dimensions as input and produces a complete set of 3D models (STEP files) for:

1.  **Panels**: Square tiles with integrated "clip" profiles on all four edges.
2.  **Connectors**: 2-way (corner), 3-way (edge), and 4-way (internal) blocks that snap onto the panel clips.
3.  **Joiners**: Perimeter pieces that bridge the gap between the panel grid and the existing window frame, including mounting holes.

## Folder Structure

- [`main.py`](main.py): **Entry point.** Orchestrates the calculation of panel sizes, layout of joiners, and generation of the final assembly. Run this to generate the STEP file.
- [`clip_profile.py`](clip_profile.py): Defines the 2D cross-section of the snap-fit clip used to connect panels to connectors and joiners.
- [`connector.py`](connector.py): Generates the 3D geometry for the various connector types (2-way, 3-way, 4-way) by subtracting slot-negative shapes from a base block. Can also be run standalone to export individual connector STEP files.
- [`joiner.py`](joiner.py): Calculates the dimensions and positions of the perimeter joiner pieces and generates their 3D geometry with mounting holes.
- [`panel_layout.py`](panel_layout.py): Contains the logic to find the optimal square panel size that maximises coverage within the available window area.
- [`patterns/`](patterns/): Decorative pattern assets (SVG, AI) for use as negative parts in your slicer. See _Applying Patterns_ below.

## Applying Patterns

Patterns are applied manually in the slicer just before printing — no code generation required. The `patterns/` directory contains ready-to-use SVG files (Voronoi and shark designs).

To apply a pattern in Bambu Studio:

1. Import the panel STEP file.
2. Right-click the panel → **Add Negative Part** → select the SVG from `patterns/`.
3. Select the SVG from the object list → right-click → **Edit SVG**.
4. Resize it to just under the panel size (e.g. 198×198mm for a 200mm panel).
5. Select both the panel and the SVG → right-click → **Align/Distribute** → **Align Left/Right center (X)**, then **Align Front/Back Center (Y)**.
6. Slice to verify the subtraction worked as expected.

### Generating new Voronoi patterns

Use the [Voronoi editor](https://voronoi-editor.web.app/):

- Set _view width_ and _view height_ to a square value (e.g. 480 — it's a vector so the exact value is arbitrary).
- Set _seeds_ to the number of holes you'd like. 10 is minimal and strong; 30 is denser with roughly twice the filament usage.
- Export as SVG.

## Technical Details for LLMs & Developers

### Geometry Logic

- **Snap-Fit System**: The system relies on a specific profile defined in [`clip_profile.py`](clip_profile.py). This profile is swept along the edges of panels and subtracted from connectors/joiners to create a friction-fit assembly.
- **Parametric Scaling**: [`panel_layout.py`](panel_layout.py) uses an iterative approach to find the best fit for square tiles within a rectangular area, respecting `min_panel_size` and `max_panel_size`.
- **Boolean Operations**: Connectors are generated using a "negative space" approach in [`connector.py`](connector.py). Instead of building complex internal geometry, it places slot-negative shapes of the parts that will plug into the connector and subtracts them from a solid block.

### Dependencies

- `build123d`: Core CAD library.
- `ocp_vscode`: Used for visualisation during development (only imported by `main.py`).

### Key Constants (in [`main.py`](main.py))

- `existing_frame_width`/`depth`: Dimensions of the window frame the screen will be mounted in.
- `panel_base_thickness`: The thickness of the main decorative tile.
- `connector_extra_height`: Additional height added to connectors for structural integrity.
