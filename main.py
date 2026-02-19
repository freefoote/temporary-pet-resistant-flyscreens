from build123d import *
from ocp_vscode import *
import pathlib
import sys
from panel_layout import calculate_optimal_panel_size
from clip_profile import clip_profile_half
from joiner import calculate_joiner_layout, print_joiner_layout, create_joiner_geometry
from connector import create_three_way_connector, create_four_way_connector, create_two_way_connector

script_directory = pathlib.Path(__file__).parent


def main():
    # *********************************
    # User configuration - flyscreen outside size.
    width = 696.0
    height = 1288.0

    # Allow command line arguments to override width and height
    # Super crude, sorry.
    if len(sys.argv) > 1:
        try:
            width = float(sys.argv[1])
        except (ValueError, IndexError):
            pass

    if len(sys.argv) > 2:
        try:
            height = float(sys.argv[2])
        except (ValueError, IndexError):
            pass


    # *********************************
    # System configuration - fixed values for generation.
    existing_frame_width = 24.0
    existing_frame_depth = 11.0

    panel_margin_to_frame = 15.0

    min_panel_size = 200.0
    max_panel_size = 300.0

    panel_internal_margin = 10.0
    panel_base_thickness = 1.6
    panel_wall_thickness = 1.6
    panel_top_joiner_thickness = 3.2
    panel_total_height = existing_frame_depth - panel_top_joiner_thickness

    panel_connector_allowance = 1.0

    connector_extra_height = 2.8 # 7 layers x 0.4mm

    # Joiner mounting hole parameters
    joiner_hole_diameter = 3.0
    joiner_hole_edge_offset = 20.0  # Distance from edge hole to piece end
    allowable_hole_area_for_edge = 15.0 # mm - area from outside of frame where holes can be placed
    joiner_hole_frame_position = allowable_hole_area_for_edge / 2  # Distance from outer edge inward

    # *********************************

    # Calculated values based on configuration.

    # Overall frame dimensions
    frame_overall_width = width
    frame_overall_height = height

    # Calculated area inside the frame (taking into account the frame width)
    frame_inside_width = frame_overall_width - (2 * existing_frame_width)
    frame_inside_height = frame_overall_height - (2 * existing_frame_width)

    # The "panel area" that we will have our custom Flyscreen panels inside.
    panel_area_width = frame_inside_width - panel_margin_to_frame
    panel_area_height = frame_inside_height - panel_margin_to_frame

    # Calculate optimal panel size
    optimal_panel = calculate_optimal_panel_size(
        panel_area_width,
        panel_area_height,
        min_panel_size,
        max_panel_size
    )

    if optimal_panel:
        print(f"\n=== Optimal Panel Configuration ===")
        print(f"Panel Area: {panel_area_width:.1f}mm × {panel_area_height:.1f}mm")
        print(f"Optimal Panel Size: {optimal_panel['panel_size']:.1f}mm square")
        print(f"Grid Layout: {optimal_panel['panels_horizontal']} × {optimal_panel['panels_vertical']} panels")
        print(f"Total Panels: {optimal_panel['total_panels']}")
        print(f"Coverage: {optimal_panel['coverage_percent']:.1f}%")
        print(f"Total Dimensions: {optimal_panel['total_width']:.1f}mm × {optimal_panel['total_height']:.1f}mm")
        print(f"Unused Space: {panel_area_width - optimal_panel['total_width']:.1f}mm (width), {panel_area_height - optimal_panel['total_height']:.1f}mm (height)")

        # Calculate joiner piece layout
        joiner_layout = calculate_joiner_layout(
            frame_overall_width,
            frame_overall_height,
            optimal_panel['total_width'],
            optimal_panel['total_height'],
            max_panel_size,  # Use max_panel_size as max joiner length
            corner_overlap=10.0
        )

        # Print the joiner layout
        print_joiner_layout(joiner_layout)

        # Create joiner geometry (returns list of separate pieces)
        joiner_pieces = create_joiner_geometry(
            joiner_layout,
            panel_base_thickness,
            joiner_hole_diameter,
            joiner_hole_edge_offset,
            joiner_hole_frame_position
        )
    else:
        print("Could not find suitable panel size within constraints")

    # The original flyscreen frame, for reference, to make sure it all fits as we expect.
    # Offset it vertically by panel_base_thickness so it sits on top of the joiners
    with BuildPart() as original_frame:
        with BuildSketch(Plane.XY.offset(panel_base_thickness)) as layout_sketch:
            Rectangle(frame_overall_width, frame_overall_height)
            Rectangle(frame_inside_width, frame_inside_height, mode=Mode.SUBTRACT)

        extrude(layout_sketch.sketch, existing_frame_depth)


    # Create a single panel (to be replicated in a grid)
    with BuildPart() as single_panel:
        # Firstly, the base part of the panel - this is the part the flyscreen goes through.
        with BuildSketch() as base_layout:
            Rectangle(optimal_panel['panel_size'], optimal_panel['panel_size'])

        print("Extruding base...")
        extrude(base_layout.sketch, panel_base_thickness)

        # Get the clip profile sketch
        clip_profile_sketch = clip_profile_half()

        # Select a side face (e.g., the face in the positive X direction)
        # sort_by(Axis.X)[-1] gets the face with the highest X coordinate
        side_face = single_panel.faces().sort_by(Axis.X)[-1]

        # Get an edge on this face that runs along the Y axis
        # Filter for edges parallel to Y axis and get the one at a corner
        side_edges = side_face.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)

        # Get the edge at the maximum Z position (top edge along Y axis)
        corner_edge = side_edges[-1]

        # Create a plane on the side face
        side_plane = Plane(side_face)

        # Position the sketch at the start of the edge
        # The sketch needs to be positioned and oriented correctly
        edge_start = corner_edge @ 0  # Get position at start of edge (0%)
        edge_direction = corner_edge % 0  # Get tangent direction at start

        # Mirror the sketch on the X axis to flip it
        mirrored_sketch = clip_profile_sketch.mirror(Plane.YZ)

        # Create a location at the edge start point with 90 degree rotation around X axis
        rotation_location = Location((0, 0, 0), (90, 0, 0))
        position_location = Location(edge_start)

        # Combine rotation and position - first rotate, then move to position
        combined_location = position_location * rotation_location

        # Move the mirrored clip profile sketch to this location on the side face
        positioned_sketch = mirrored_sketch.moved(combined_location)

        # Sweep the sketch along the edge to create the clip extrusion
        print("Extruding clip profile along edge...")
        clip_extrusion = sweep(positioned_sketch.faces()[0], path=corner_edge)

        # Create 4 copies of the clip extrusion, one for each side of the square panel
        # Rotate around the Z axis at 90-degree intervals
        print("Creating polar array of clips on all four sides...")
        for angle in [0, 90, 180, 270]:
            # Create a rotation location around the Z axis (center of panel)
            rotation = Location((0, 0, 0), (0, 0, angle))
            # Add the rotated clip to the panel
            single_panel.part += clip_extrusion.locate(rotation)


    # Now create a grid of panels based on optimal_panel configuration
    print(f"\n=== Creating Panel Grid ===")
    print(f"Creating {optimal_panel['panels_horizontal']} × {optimal_panel['panels_vertical']} grid...")

    # Create panels as separate parts in a list
    individual_panels = []
    cols = optimal_panel['panels_horizontal']
    rows = optimal_panel['panels_vertical']
    p_size = optimal_panel['panel_size']

    for i in range(cols):
        for j in range(rows):
            # Calculate position for this panel
            x_pos = (i - (cols - 1) / 2) * p_size
            y_pos = (j - (rows - 1) / 2) * p_size

            # Move the panel to its grid position
            positioned_panel = single_panel.part.moved(Location((x_pos, y_pos, 0)))
            individual_panels.append(positioned_panel)

    print(f"✓ Grid complete: {len(individual_panels)} panels created")

    # Generate Connectors
    print("\n=== Generating Connectors ===")

    # Generate base connector shapes
    c3_base = create_three_way_connector(
        panel_base_thickness=panel_base_thickness,
        connector_extra_height=connector_extra_height
    )
    c4_base = create_four_way_connector(
        panel_base_thickness=panel_base_thickness,
        connector_extra_height=connector_extra_height
    )
    c2_base = create_two_way_connector(
        panel_base_thickness=panel_base_thickness,
        connector_extra_height=connector_extra_height
    )

    connectors = []

    # 1. Internal 4-Way Connectors
    print("Placing 4-way connectors...")
    for i in range(cols - 1):
        for j in range(rows - 1):
            # Calculate position between panels
            # Grid is centered at (0,0)
            # X: (i - (cols-1)/2 + 0.5) * p_size
            x_pos = (i - (cols - 1) / 2 + 0.5) * p_size
            y_pos = (j - (rows - 1) / 2 + 0.5) * p_size

            connectors.append(c4_base.moved(Location((x_pos, y_pos))))

    # 2. Edge 3-Way Connectors
    print("Placing 3-way connectors...")

    # Top Edge (Joiner Up)
    y_top = (rows * p_size) / 2
    for i in range(cols - 1):
        x_pos = (i - (cols - 1) / 2 + 0.5) * p_size
        connectors.append(c3_base.moved(Location((x_pos, y_top))))

    # Bottom Edge (Joiner Down - Rotate 180)
    y_bottom = -(rows * p_size) / 2
    for i in range(cols - 1):
        x_pos = (i - (cols - 1) / 2 + 0.5) * p_size
        connectors.append(c3_base.rotate(Axis.Z, 180).moved(Location((x_pos, y_bottom))))

    # Right Edge (Joiner Right - Rotate -90)
    x_right = (cols * p_size) / 2
    for j in range(rows - 1):
        y_pos = (j - (rows - 1) / 2 + 0.5) * p_size
        connectors.append(c3_base.rotate(Axis.Z, -90).moved(Location((x_right, y_pos))))

    # Left Edge (Joiner Left - Rotate 90)
    x_left = -(cols * p_size) / 2
    for j in range(rows - 1):
        y_pos = (j - (rows - 1) / 2 + 0.5) * p_size
        connectors.append(c3_base.rotate(Axis.Z, 90).moved(Location((x_left, y_pos))))

    # 3. Corner 2-Way Connectors
    print("Placing 2-way connectors...")

    # Top-Left (Default orientation: Joiner Top & Left)
    connectors.append(c2_base.moved(Location((x_left, y_top))))

    # Top-Right (Rotate -90: Joiner Right & Top)
    connectors.append(c2_base.rotate(Axis.Z, -90).moved(Location((x_right, y_top))))

    # Bottom-Right (Rotate 180: Joiner Bottom & Right)
    connectors.append(c2_base.rotate(Axis.Z, 180).moved(Location((x_right, y_bottom))))

    # Bottom-Left (Rotate 90: Joiner Left & Bottom)
    connectors.append(c2_base.rotate(Axis.Z, 90).moved(Location((x_left, y_bottom))))

    print(f"✓ Placed {len(connectors)} connectors")

    # Remove objects that we don't want to appear in show_all().
    del single_panel
    del layout_sketch
    del base_layout
    del clip_profile_sketch
    del side_face
    del mirrored_sketch
    del positioned_sketch
    del clip_extrusion
    del c3_base
    del c4_base
    del c2_base

    # Export all components to a single STEP file
    print("\n=== Exporting STEP File ===")

    # Generate filename based on frame dimensions
    filename = f"flyscreen_{int(frame_overall_width)}x{int(frame_overall_height)}.step"

    # Collect all the solids we want to export
    parts_to_export = []

    # Add individual panel solids
    for panel in individual_panels:
        for solid in panel.solids():
            parts_to_export.append(solid)

    # Add original frame solids
    for solid in original_frame.part.solids():
        parts_to_export.append(solid)

    # Add connector solids
    for connector in connectors:
        for solid in connector.solids():
            parts_to_export.append(solid)

    # Add joiner piece solids
    for joiner in joiner_pieces:
        for solid in joiner.solids():
            parts_to_export.append(solid)

    # Create a compound from all solids
    export_compound = Compound(parts_to_export)

    # Export to STEP file
    export_step(export_compound, filename)
    print(f"✓ Exported to {filename}")
    print(f"  Total parts: {len(parts_to_export)}")

    # Don't show the export compound in the preview.
    del export_compound

    show_all()


if __name__ == "__main__":
    main()
