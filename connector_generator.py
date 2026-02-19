from build123d import *
from clip_profile import clip_profile_half
from ocp_vscode import *

# --- Helper Functions ---

def get_profile_height():
    profile_sketch = clip_profile_half()
    profile_bbox = profile_sketch.bounding_box()
    return profile_bbox.max.Y

def create_mock_panel(size=50.0, thickness=2.0, clips=['top', 'bottom', 'left', 'right']):
    """
    Creates a mock panel centered at (0,0) with clips on specified sides.
    """
    profile_sketch = clip_profile_half()

    with BuildPart() as panel:
        with BuildSketch(Plane.XY):
            Rectangle(size, size)
        extrude(amount=thickness)

        # Base Clip Construction (Right side, facing +X)
        # 1. Get Max X face.
        # 2. Get Top Z edge.
        # 3. Mirror profile on YZ.
        # 4. Rotate 90 X.
        # 5. Sweep.

        right_face = panel.faces().sort_by(Axis.X)[-1]
        right_edge = right_face.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)[-1]

        edge_start = right_edge @ 0
        mirrored_sketch = profile_sketch.mirror(Plane.YZ)
        rotation_location = Location((0, 0, 0), (90, 0, 0))
        position_location = Location(edge_start)
        combined_location = position_location * rotation_location

        positioned_sketch = mirrored_sketch.moved(combined_location)
        base_clip = sweep(positioned_sketch.faces()[0], path=right_edge)

        # Add clips based on request
        if 'right' in clips:
            panel.part += base_clip # Angle 0

        if 'top' in clips:
            panel.part += base_clip.rotate(Axis.Z, 90)

        if 'left' in clips:
            panel.part += base_clip.rotate(Axis.Z, 180)

        if 'bottom' in clips:
            panel.part += base_clip.rotate(Axis.Z, 270)

    return panel.part

def create_mock_joiner(length=50.0, width=20.0, thickness=2.0, side='top'):
    """
    Creates a mock joiner piece.
    side='top': Joiner is at Y > 0, clip on bottom edge (facing -Y).
    side='left': Joiner is at X < 0, clip on right edge (facing +X).
    """
    profile_sketch = clip_profile_half()

    with BuildPart() as joiner:
        with BuildSketch(Plane.XY):
            Rectangle(length, width)
        extrude(amount=thickness)

        if side == 'top':
            # Clip on bottom edge (min Y), facing -Y (towards panels)
            # Logic from joiner_calculator.py (Top Edge Segments)
            # "Rotate 90 X, then 90 Z"

            bottom_face = joiner.faces().sort_by(Axis.Y)[0]
            bottom_edge = bottom_face.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)[-1]

            edge_start = bottom_edge @ 0
            rotation_location = Location((0, 0, 0), (0, 0, 90)) * Location((0, 0, 0), (90, 0, 0))
            position_location = Location(edge_start)
            combined_location = position_location * rotation_location

            positioned_clip = profile_sketch.moved(combined_location)
            clip_extrusion = sweep(positioned_clip.faces()[0], path=bottom_edge)
            joiner.part += clip_extrusion

        elif side == 'left':
            # Clip on right edge (max X), facing +X (towards panels)
            # Logic from joiner_calculator.py (Left Edge Segments)
            # "Rotate 90 X, no Z rotation needed" (Wait, code says: "Rotate 90° around X, no Z rotation needed")
            # And "mirrored_clip = clip_profile_sketch.mirror(Plane.YZ)"

            right_face = joiner.faces().sort_by(Axis.X)[-1]
            right_edge = right_face.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)[-1]

            edge_start = right_edge @ 0
            mirrored_clip = profile_sketch.mirror(Plane.YZ)
            rotation_location = Location((0, 0, 0), (90, 0, 0))
            position_location = Location(edge_start)
            combined_location = position_location * rotation_location

            positioned_clip = mirrored_clip.moved(combined_location)
            clip_extrusion = sweep(positioned_clip.faces()[0], path=right_edge)
            joiner.part += clip_extrusion

    return joiner.part

# --- Connector Generators ---

def create_three_way_connector(
    panel_base_thickness=2.0,
    connector_length=40.0,
    connector_width=9.6,
    connector_extra_height=3.0,
    export_file=None
):
    """
    Creates a 3-way connector (T-junction: 2 panels, 1 joiner).
    """
    profile_height = get_profile_height()
    start_z = panel_base_thickness
    end_z = panel_base_thickness + profile_height + connector_extra_height
    block_height = end_z - start_z

    negatives = []

    # 1. Top Joiner (Y > 0)
    # Positioned so its bottom edge is at Y=0
    joiner_width = 20.0
    joiner_length = connector_length + 10.0
    joiner = create_mock_joiner(length=joiner_length, width=joiner_width, thickness=panel_base_thickness, side='top')
    # Move to position: Center Y at joiner_width/2
    negatives.append(joiner.moved(Location((0, joiner_width/2))))

    # 2. Panel Left (X < 0, Y < 0)
    # Positioned so Top-Right corner is at (0,0)
    panel_size = 50.0
    panel_left = create_mock_panel(size=panel_size, thickness=panel_base_thickness, clips=['top', 'right'])
    negatives.append(panel_left.moved(Location((-panel_size/2, -panel_size/2))))

    # 3. Panel Right (X > 0, Y < 0)
    # Positioned so Top-Left corner is at (0,0)
    panel_right = create_mock_panel(size=panel_size, thickness=panel_base_thickness, clips=['top', 'left'])
    negatives.append(panel_right.moved(Location((panel_size/2, -panel_size/2))))

    # Create Connector Block
    with BuildPart() as connector:
        with BuildSketch(Plane.XY.offset(start_z)):
            Rectangle(connector_length, connector_width)
        extrude(amount=block_height)

        for negative in negatives:
            connector.part -= negative

    if export_file:
        export_step(connector.part, export_file)

    return connector.part

def create_four_way_connector(
    panel_base_thickness=2.0,
    connector_size=40.0, # Square connector for 4-way? Or cross? Let's assume square/cross.
    connector_width=9.6, # Width of the arms
    connector_extra_height=3.0,
    export_file=None
):
    """
    Creates a 4-way connector (Intersection of 4 panels).
    """
    profile_height = get_profile_height()
    start_z = panel_base_thickness
    end_z = panel_base_thickness + profile_height + connector_extra_height
    block_height = end_z - start_z

    negatives = []
    panel_size = 50.0

    # 1. Top-Left Panel (X < 0, Y > 0) -> Clips: Bottom, Right
    panel_tl = create_mock_panel(size=panel_size, thickness=panel_base_thickness, clips=['bottom', 'right'])
    negatives.append(panel_tl.moved(Location((-panel_size/2, panel_size/2))))

    # 2. Top-Right Panel (X > 0, Y > 0) -> Clips: Bottom, Left
    panel_tr = create_mock_panel(size=panel_size, thickness=panel_base_thickness, clips=['bottom', 'left'])
    negatives.append(panel_tr.moved(Location((panel_size/2, panel_size/2))))

    # 3. Bottom-Left Panel (X < 0, Y < 0) -> Clips: Top, Right
    panel_bl = create_mock_panel(size=panel_size, thickness=panel_base_thickness, clips=['top', 'right'])
    negatives.append(panel_bl.moved(Location((-panel_size/2, -panel_size/2))))

    # 4. Bottom-Right Panel (X > 0, Y < 0) -> Clips: Top, Left
    panel_br = create_mock_panel(size=panel_size, thickness=panel_base_thickness, clips=['top', 'left'])
    negatives.append(panel_br.moved(Location((panel_size/2, -panel_size/2))))

    # Create Connector Block (Cross shape)
    with BuildPart() as connector:
        with BuildSketch(Plane.XY.offset(start_z)):
            # Cross shape: Two rectangles
            Rectangle(connector_size, connector_width)
            Rectangle(connector_width, connector_size)
        extrude(amount=block_height)

        for negative in negatives:
            connector.part -= negative

    if export_file:
        export_step(connector.part, export_file)

    return connector.part

def create_two_way_connector(
    panel_base_thickness=2.0,
    connector_length=40.0, # Length of arms
    connector_width=9.6,
    connector_extra_height=3.0,
    export_file=None
):
    """
    Creates a 2-way connector (Corner: 1 Panel, 2 Joiners).
    Let's assume Top-Left Corner of the frame.
    - Top Joiner (Y > 0)
    - Left Joiner (X < 0)
    - Panel (Bottom-Right quadrant relative to corner)
    """
    profile_height = get_profile_height()
    start_z = panel_base_thickness
    end_z = panel_base_thickness + profile_height + connector_extra_height
    block_height = end_z - start_z

    negatives = []

    # 1. Top Joiner (Y > 0)
    joiner_width = 20.0
    joiner_length = connector_length + 10.0
    joiner_top = create_mock_joiner(length=joiner_length, width=joiner_width, thickness=panel_base_thickness, side='top')
    # Position: Center Y at joiner_width/2. Center X at joiner_length/2 (extending right from corner)
    # Wait, Top-Left corner.
    # Top Joiner extends Right. Left Joiner extends Down.
    # Corner is at (0,0).
    # Top Joiner: Starts at X=0, goes Right. Y > 0.
    # Left Joiner: Starts at Y=0, goes Down. X < 0.

    # Top Joiner Mock: Centered at (0,0).
    # We want it to start at X=0 and go Right.
    # So shift X by joiner_length/2.
    # Shift Y by joiner_width/2.
    negatives.append(joiner_top.moved(Location((joiner_length/2, joiner_width/2))))

    # 2. Left Joiner (X < 0)
    # Left Joiner Mock: Centered at (0,0).
    # We want it to start at Y=0 and go Down.
    # So shift Y by -joiner_length/2.
    # Shift X by -joiner_width/2.
    # Note: create_mock_joiner(side='left') creates a horizontal piece?
    # No, `Rectangle(length, width)`.
    # If side='left', it puts clip on Right Edge (Max X).
    # If we want a Vertical joiner, we should rotate the mock joiner 90 degrees.
    # Or create a specific vertical mock joiner.
    # Let's rotate the 'left' joiner mock.
    # `create_mock_joiner` creates a horizontal rectangle.
    # If we rotate it 90 deg, Length becomes Height. Width becomes Width.
    # Clip on Right Edge (Max X) becomes Clip on Bottom Edge (Min Y)? No.
    # Rotate 90 Z: X -> Y. Y -> -X.
    # Right Edge (+X) -> Top Edge (+Y).
    # We want Left Joiner (Vertical). Inside edge is Right (+X).
    # So we need a clip on +X.
    # If we take the mock joiner (Horizontal, clip on +X) and rotate it?
    # No, if it's horizontal, clip on +X is the short edge.
    # `create_mock_joiner` puts clip on the LONG edge for 'top'.
    # For 'left', I implemented: `right_face = joiner.faces().sort_by(Axis.X)[-1]` (Short edge if length > width).
    # Wait, `Rectangle(length, width)`. Length is X. Width is Y.
    # Usually Length > Width.
    # So 'top' puts clip on Bottom Edge (Long).
    # 'left' puts clip on Right Edge (Short).
    # This seems wrong for a "Left Joiner" which is a long vertical piece.
    # A Left Joiner is Vertical. Its "Inside" is the Right edge (Long edge).

    # Let's fix `create_mock_joiner` to handle orientation better or just rotate the result.
    # Actually, let's just make a specific "Vertical Joiner" mock.

    joiner_vert = create_mock_joiner(length=joiner_length, width=joiner_width, thickness=panel_base_thickness, side='top')
    # This has clip on Bottom Edge (-Y).
    # We want Left Joiner. Vertical. Inside is Right (+X).
    # If we rotate this 90 degrees Z.
    # Bottom Edge (-Y) -> Right Edge (+X).
    # This is exactly what we want!
    # So we take a 'top' joiner and rotate it 90 degrees.

    # Position:
    # Starts at Y=0, goes Down.
    # So Center Y is -joiner_length/2.
    # Center X is -joiner_width/2.
    negatives.append(joiner_vert.rotate(Axis.Z, 90).moved(Location((-joiner_width/2, -joiner_length/2))))

    # 3. Panel (Bottom-Right quadrant)
    # X > 0, Y < 0.
    # Clips on Top and Left.
    panel_size = 50.0
    panel = create_mock_panel(size=panel_size, thickness=panel_base_thickness, clips=['top', 'left'])
    negatives.append(panel.moved(Location((panel_size/2, -panel_size/2))))

    # Create Connector Block (L shape)
    with BuildPart() as connector:
        with BuildSketch(Plane.XY.offset(start_z)):
            # L shape
            with Locations((connector_length/2, 0)):
                Rectangle(connector_length, connector_width)
            with Locations((0, -connector_length/2)):
                Rectangle(connector_width, connector_length)
        extrude(amount=block_height)

        for negative in negatives:
            connector.part -= negative

    if export_file:
        export_step(connector.part, export_file)

    return connector.part

if __name__ == "__main__":
    print("Generating connectors...")
    c3 = create_three_way_connector(export_file="connector_3way.step")
    c4 = create_four_way_connector(export_file="connector_4way.step")
    c2 = create_two_way_connector(export_file="connector_2way.step")
    print("Done.")

    show_all()