from build123d import *
from clip_profile import clip_profile_half

# --- Private slot-negative helpers ---
# These create solid geometry matching the parts that plug INTO a connector,
# used as boolean subtractions to cut the receiver slots out of the connector block.

def _panel_slot_negative(size=50.0, thickness=2.0, clips=['top', 'bottom', 'left', 'right']):
    """
    Creates the negative (mating) shape of a panel centered at (0,0).
    Used to subtract receiver slots from connector blocks.
    clips: which edges carry the clip profile.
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

def _joiner_slot_negative(length=50.0, width=20.0, thickness=2.0, side='top'):
    """
    Creates the negative (mating) shape of a joiner piece.
    Used to subtract receiver slots from connector blocks.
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

# --- Helper ---

def _get_profile_height():
    profile_sketch = clip_profile_half()
    profile_bbox = profile_sketch.bounding_box()
    return profile_bbox.max.Y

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
    profile_height = _get_profile_height()
    start_z = panel_base_thickness
    end_z = panel_base_thickness + profile_height + connector_extra_height
    block_height = end_z - start_z

    negatives = []

    # 1. Top Joiner (Y > 0)
    # Positioned so its bottom edge is at Y=0
    joiner_width = 20.0
    joiner_length = connector_length + 10.0
    joiner = _joiner_slot_negative(length=joiner_length, width=joiner_width, thickness=panel_base_thickness, side='top')
    # Move to position: Center Y at joiner_width/2
    negatives.append(joiner.moved(Location((0, joiner_width/2))))

    # 2. Panel Left (X < 0, Y < 0)
    # Positioned so Top-Right corner is at (0,0)
    panel_size = 50.0
    panel_left = _panel_slot_negative(size=panel_size, thickness=panel_base_thickness, clips=['top', 'right'])
    negatives.append(panel_left.moved(Location((-panel_size/2, -panel_size/2))))

    # 3. Panel Right (X > 0, Y < 0)
    # Positioned so Top-Left corner is at (0,0)
    panel_right = _panel_slot_negative(size=panel_size, thickness=panel_base_thickness, clips=['top', 'left'])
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
    connector_size=40.0,
    connector_width=9.6,
    connector_extra_height=3.0,
    export_file=None
):
    """
    Creates a 4-way connector (Intersection of 4 panels).
    """
    profile_height = _get_profile_height()
    start_z = panel_base_thickness
    end_z = panel_base_thickness + profile_height + connector_extra_height
    block_height = end_z - start_z

    negatives = []
    panel_size = 50.0

    # 1. Top-Left Panel (X < 0, Y > 0) -> Clips: Bottom, Right
    panel_tl = _panel_slot_negative(size=panel_size, thickness=panel_base_thickness, clips=['bottom', 'right'])
    negatives.append(panel_tl.moved(Location((-panel_size/2, panel_size/2))))

    # 2. Top-Right Panel (X > 0, Y > 0) -> Clips: Bottom, Left
    panel_tr = _panel_slot_negative(size=panel_size, thickness=panel_base_thickness, clips=['bottom', 'left'])
    negatives.append(panel_tr.moved(Location((panel_size/2, panel_size/2))))

    # 3. Bottom-Left Panel (X < 0, Y < 0) -> Clips: Top, Right
    panel_bl = _panel_slot_negative(size=panel_size, thickness=panel_base_thickness, clips=['top', 'right'])
    negatives.append(panel_bl.moved(Location((-panel_size/2, -panel_size/2))))

    # 4. Bottom-Right Panel (X > 0, Y < 0) -> Clips: Top, Left
    panel_br = _panel_slot_negative(size=panel_size, thickness=panel_base_thickness, clips=['top', 'left'])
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
    connector_length=40.0,
    connector_width=9.6,
    connector_extra_height=3.0,
    export_file=None
):
    """
    Creates a 2-way connector (Corner: 1 Panel, 2 Joiners).
    Oriented as Top-Left Corner of the frame:
    - Top Joiner (Y > 0)
    - Left Joiner (X < 0)
    - Panel (Bottom-Right quadrant relative to corner)
    """
    profile_height = _get_profile_height()
    start_z = panel_base_thickness
    end_z = panel_base_thickness + profile_height + connector_extra_height
    block_height = end_z - start_z

    negatives = []

    # 1. Top Joiner (Y > 0)
    joiner_width = 20.0
    joiner_length = connector_length + 10.0
    joiner_top = _joiner_slot_negative(length=joiner_length, width=joiner_width, thickness=panel_base_thickness, side='top')
    # Top Joiner: Starts at X=0, goes Right. Y > 0.
    # Shift X by joiner_length/2. Shift Y by joiner_width/2.
    negatives.append(joiner_top.moved(Location((joiner_length/2, joiner_width/2))))

    # 2. Left Joiner (X < 0)
    # Take a 'top' joiner and rotate it 90 degrees to make it vertical.
    # Bottom Edge (-Y) -> Right Edge (+X): exactly the inside edge of the left joiner.
    joiner_vert = _joiner_slot_negative(length=joiner_length, width=joiner_width, thickness=panel_base_thickness, side='top')
    # Position: Starts at Y=0, goes Down. Center Y is -joiner_length/2. Center X is -joiner_width/2.
    negatives.append(joiner_vert.rotate(Axis.Z, 90).moved(Location((-joiner_width/2, -joiner_length/2))))

    # 3. Panel (Bottom-Right quadrant)
    # X > 0, Y < 0. Clips on Top and Left.
    panel_size = 50.0
    panel = _panel_slot_negative(size=panel_size, thickness=panel_base_thickness, clips=['top', 'left'])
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
    from ocp_vscode import show_all
    print("Generating connectors...")
    c3 = create_three_way_connector(export_file="connector_3way.step")
    c4 = create_four_way_connector(export_file="connector_4way.step")
    c2 = create_two_way_connector(export_file="connector_2way.step")
    print("Done.")
    show_all()
