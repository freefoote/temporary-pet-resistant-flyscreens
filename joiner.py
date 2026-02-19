from build123d import *
from clip_profile import clip_profile_half

def calculate_joiner_layout(frame_overall_width, frame_overall_height,
                           total_panels_width, total_panels_height,
                           max_joiner_length, corner_overlap=10.0):
    """
    Calculate the layout of joiner pieces to connect panel grid to outer frame.

    Args:
        frame_overall_width: Total frame outer width (mm)
        frame_overall_height: Total frame outer height (mm)
        total_panels_width: Actual width covered by panel grid (mm)
        total_panels_height: Actual height covered by panel grid (mm)
        max_joiner_length: Maximum length for a single joiner piece (mm)
        corner_overlap: Extra overlap for corner pieces to extend past edges (mm)

    Returns:
        dict containing:
            - gaps: dict with 'horizontal' and 'vertical' gap sizes
            - edges: dict with 'top', 'bottom', 'left', 'right' edge piece layouts
            - corners: dict with corner piece specifications
    """

    # Calculate the distance from panel edges to frame outer edges
    # Panels are centered, so each side gets equal joiner width
    total_gap_horizontal = frame_overall_width - total_panels_width
    total_gap_vertical = frame_overall_height - total_panels_height

    # Joiner width on each side (from panel edge to frame outer edge)
    joiner_width_horizontal = total_gap_horizontal / 2
    joiner_width_vertical = total_gap_vertical / 2

    result = {
        'gaps': {
            'horizontal_total': total_gap_horizontal,
            'vertical_total': total_gap_vertical,
            'horizontal_per_side': joiner_width_horizontal,
            'vertical_per_side': joiner_width_vertical
        },
        'edges': {},
        'corners': {}
    }

    # Calculate edge pieces
    # Edge pieces should be shortened to account for corner overlap
    # This prevents edges from overlapping with corners

    # Top and bottom edges span the panel width minus corner overlaps on each side
    horizontal_edge_length = total_panels_width - (2 * corner_overlap)
    num_horizontal_segments = max(1, int(horizontal_edge_length / max_joiner_length) +
                                  (1 if horizontal_edge_length % max_joiner_length > 0 else 0))
    horizontal_segment_length = horizontal_edge_length / num_horizontal_segments

    result['edges']['top'] = {
        'total_length': horizontal_edge_length,
        'width': joiner_width_vertical,
        'num_segments': num_horizontal_segments,
        'segment_length': horizontal_segment_length,
        'segments': []
    }

    # Calculate positions for top edge segments
    # Position them from panel edge to frame outer edge
    for i in range(num_horizontal_segments):
        x_offset = i * horizontal_segment_length - (horizontal_edge_length / 2)
        result['edges']['top']['segments'].append({
            'index': i,
            'length': horizontal_segment_length,
            'width': joiner_width_vertical,
            'position': {
                'x': x_offset + (horizontal_segment_length / 2),
                'y': (total_panels_height / 2) + (joiner_width_vertical / 2),
                'z': 0
            }
        })

    # Bottom edge (same as top but mirrored)
    result['edges']['bottom'] = {
        'total_length': horizontal_edge_length,
        'width': joiner_width_vertical,
        'num_segments': num_horizontal_segments,
        'segment_length': horizontal_segment_length,
        'segments': []
    }

    for i in range(num_horizontal_segments):
        x_offset = i * horizontal_segment_length - (horizontal_edge_length / 2)
        result['edges']['bottom']['segments'].append({
            'index': i,
            'length': horizontal_segment_length,
            'width': joiner_width_vertical,
            'position': {
                'x': x_offset + (horizontal_segment_length / 2),
                'y': -(total_panels_height / 2) - (joiner_width_vertical / 2),
                'z': 0
            }
        })

    # Left and right edges span the panel height minus corner overlaps on each side
    vertical_edge_length = total_panels_height - (2 * corner_overlap)
    num_vertical_segments = max(1, int(vertical_edge_length / max_joiner_length) +
                                (1 if vertical_edge_length % max_joiner_length > 0 else 0))
    vertical_segment_length = vertical_edge_length / num_vertical_segments

    result['edges']['left'] = {
        'total_length': vertical_edge_length,
        'width': joiner_width_horizontal,
        'num_segments': num_vertical_segments,
        'segment_length': vertical_segment_length,
        'segments': []
    }

    # Calculate positions for left edge segments
    for i in range(num_vertical_segments):
        y_offset = i * vertical_segment_length - (vertical_edge_length / 2)
        result['edges']['left']['segments'].append({
            'index': i,
            'length': vertical_segment_length,
            'width': joiner_width_horizontal,
            'position': {
                'x': -(total_panels_width / 2) - (joiner_width_horizontal / 2),
                'y': y_offset + (vertical_segment_length / 2),
                'z': 0
            }
        })

    # Right edge (same as left but mirrored)
    result['edges']['right'] = {
        'total_length': vertical_edge_length,
        'width': joiner_width_horizontal,
        'num_segments': num_vertical_segments,
        'segment_length': vertical_segment_length,
        'segments': []
    }

    for i in range(num_vertical_segments):
        y_offset = i * vertical_segment_length - (vertical_edge_length / 2)
        result['edges']['right']['segments'].append({
            'index': i,
            'length': vertical_segment_length,
            'width': joiner_width_horizontal,
            'position': {
                'x': (total_panels_width / 2) + (joiner_width_horizontal / 2),
                'y': y_offset + (vertical_segment_length / 2),
                'z': 0
            }
        })

    # Calculate corner pieces
    # Corners should overlap the edges by corner_overlap amount
    corner_width = joiner_width_horizontal + corner_overlap
    corner_height = joiner_width_vertical + corner_overlap

    result['corners'] = {
        'width': corner_width,
        'height': corner_height,
        'overlap': corner_overlap,
        'pieces': {
            'top_left': {
                'position': {
                    'x': -(frame_overall_width / 2) + (corner_width / 2),
                    'y': (frame_overall_height / 2) - (corner_height / 2),
                    'z': 0
                },
                'size': {'width': corner_width, 'height': corner_height}
            },
            'top_right': {
                'position': {
                    'x': (frame_overall_width / 2) - (corner_width / 2),
                    'y': (frame_overall_height / 2) - (corner_height / 2),
                    'z': 0
                },
                'size': {'width': corner_width, 'height': corner_height}
            },
            'bottom_left': {
                'position': {
                    'x': -(frame_overall_width / 2) + (corner_width / 2),
                    'y': -(frame_overall_height / 2) + (corner_height / 2),
                    'z': 0
                },
                'size': {'width': corner_width, 'height': corner_height}
            },
            'bottom_right': {
                'position': {
                    'x': (frame_overall_width / 2) - (corner_width / 2),
                    'y': -(frame_overall_height / 2) + (corner_height / 2),
                    'z': 0
                },
                'size': {'width': corner_width, 'height': corner_height}
            }
        }
    }

    return result


def print_joiner_layout(layout):
    """
    Pretty print the joiner layout information.
    """
    print("\n=== Joiner Piece Layout ===")

    # Print gaps
    print("\nGaps to Fill:")
    print(f"  Horizontal (total): {layout['gaps']['horizontal_total']:.1f}mm")
    print(f"  Vertical (total): {layout['gaps']['vertical_total']:.1f}mm")
    print(f"  Per side (horizontal): {layout['gaps']['horizontal_per_side']:.1f}mm")
    print(f"  Per side (vertical): {layout['gaps']['vertical_per_side']:.1f}mm")

    # Print edge pieces
    print("\nEdge Pieces:")
    for edge_name in ['top', 'bottom', 'left', 'right']:
        edge = layout['edges'][edge_name]
        print(f"\n  {edge_name.upper()}:")
        print(f"    Total length: {edge['total_length']:.1f}mm")
        print(f"    Width: {edge['width']:.1f}mm")
        print(f"    Number of segments: {edge['num_segments']}")
        print(f"    Segment length: {edge['segment_length']:.1f}mm")
        if edge['num_segments'] > 1:
            print(f"    (Split into {edge['num_segments']} pieces to stay under max length)")

    # Print corners
    print("\nCorner Pieces:")
    print(f"  Size: {layout['corners']['width']:.1f}mm × {layout['corners']['height']:.1f}mm")
    print(f"  Overlap: {layout['corners']['overlap']:.1f}mm (extends past edge pieces for alignment)")
    print(f"  Total corners: 4 (top-left, top-right, bottom-left, bottom-right)")

    # Print summary
    total_edge_pieces = sum(layout['edges'][e]['num_segments'] for e in ['top', 'bottom', 'left', 'right'])
    total_corner_pieces = 4
    print(f"\n=== Summary ===")
    print(f"Total edge pieces: {total_edge_pieces}")
    print(f"Total corner pieces: {total_corner_pieces}")
    print(f"Total joiner pieces: {total_edge_pieces + total_corner_pieces}")


def create_joiner_geometry(joiner_layout, thickness, hole_diameter, hole_edge_offset, hole_frame_position):
    """
    Create the 3D geometry for all joiner pieces as separate parts.

    Args:
        joiner_layout: Layout dict from calculate_joiner_layout()
        thickness: Extrusion thickness (typically panel_base_thickness)
        hole_diameter: Diameter of mounting holes (mm)
        hole_edge_offset: Distance from edge holes to piece ends (mm)
        hole_frame_position: Distance from outer edge to hole center (mm)

    Returns:
        List of BuildPart objects, each representing a separate joiner piece
    """

    print("\n=== Creating Joiner Geometry ===")

    joiner_pieces = []

    # Create edge pieces with mounting holes
    print("\nCreating edge pieces with mounting holes...")

    # Get the clip profile for joiners (mirrored from panel clips)
    clip_profile_sketch = clip_profile_half()

    # Top edge segments (inside edge is bottom - facing panels)
    for segment in joiner_layout['edges']['top']['segments']:
        print(f"  Top edge segment {segment['index'] + 1}/{joiner_layout['edges']['top']['num_segments']}")
        with BuildPart() as piece:
            with BuildSketch(Plane.XY.offset(segment['position']['z'])) as edge_sketch:
                with Locations((segment['position']['x'], segment['position']['y'])):
                    Rectangle(segment['length'], segment['width'])
            extrude(edge_sketch.sketch, thickness)

            # Add three mounting holes
            hole_y = segment['position']['y'] + (segment['width'] / 2) - hole_frame_position
            hole_x_left = segment['position']['x'] - (segment['length'] / 2) + hole_edge_offset
            hole_x_center = segment['position']['x']
            hole_x_right = segment['position']['x'] + (segment['length'] / 2) - hole_edge_offset

            with BuildSketch(Plane.XY.offset(segment['position']['z'])) as holes:
                with Locations((hole_x_left, hole_y), (hole_x_center, hole_y), (hole_x_right, hole_y)):
                    Circle(hole_diameter / 2)
            extrude(holes.sketch, thickness, mode=Mode.SUBTRACT)

            # Add clip profile on inside edge (bottom edge - facing panels)
            bottom_face = piece.faces().sort_by(Axis.Y)[0]
            bottom_edges = bottom_face.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)
            bottom_edge = bottom_edges[-1]

            edge_start = bottom_edge @ 0

            # Rotate 90 X, then 90 Z
            rotation_location = Location((0, 0, 0), (0, 0, 90)) * Location((0, 0, 0), (90, 0, 0))
            position_location = Location(edge_start)
            combined_location = position_location * rotation_location

            positioned_clip = clip_profile_sketch.moved(combined_location)

            clip_extrusion = sweep(positioned_clip.faces()[0], path=bottom_edge)
            piece.part += clip_extrusion
        joiner_pieces.append(piece)

    # Bottom edge segments (inside edge is top - facing panels)
    for segment in joiner_layout['edges']['bottom']['segments']:
        print(f"  Bottom edge segment {segment['index'] + 1}/{joiner_layout['edges']['bottom']['num_segments']}")
        with BuildPart() as piece:
            with BuildSketch(Plane.XY.offset(segment['position']['z'])) as edge_sketch:
                with Locations((segment['position']['x'], segment['position']['y'])):
                    Rectangle(segment['length'], segment['width'])
            extrude(edge_sketch.sketch, thickness)

            # Add three mounting holes
            hole_y = segment['position']['y'] - (segment['width'] / 2) + hole_frame_position
            hole_x_left = segment['position']['x'] - (segment['length'] / 2) + hole_edge_offset
            hole_x_center = segment['position']['x']
            hole_x_right = segment['position']['x'] + (segment['length'] / 2) - hole_edge_offset

            with BuildSketch(Plane.XY.offset(segment['position']['z'])) as holes:
                with Locations((hole_x_left, hole_y), (hole_x_center, hole_y), (hole_x_right, hole_y)):
                    Circle(hole_diameter / 2)
            extrude(holes.sketch, thickness, mode=Mode.SUBTRACT)

            # Add clip profile on inside edge (top edge - facing panels)
            top_face = piece.faces().sort_by(Axis.Y)[-1]
            top_edges = top_face.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)
            top_edge = top_edges[-1]

            edge_start = top_edge @ 0

            # Rotate 90 X, then -90 Z
            rotation_location = Location((0, 0, 0), (0, 0, -90)) * Location((0, 0, 0), (90, 0, 0))
            position_location = Location(edge_start)
            combined_location = position_location * rotation_location

            positioned_clip = clip_profile_sketch.moved(combined_location)

            clip_extrusion = sweep(positioned_clip.faces()[0], path=top_edge)
            piece.part += clip_extrusion
        joiner_pieces.append(piece)

    # Left edge segments (inside edge is right - facing panels)
    for segment in joiner_layout['edges']['left']['segments']:
        print(f"  Left edge segment {segment['index'] + 1}/{joiner_layout['edges']['left']['num_segments']}")
        with BuildPart() as piece:
            with BuildSketch(Plane.XY.offset(segment['position']['z'])) as edge_sketch:
                with Locations((segment['position']['x'], segment['position']['y'])):
                    Rectangle(segment['width'], segment['length'])
            extrude(edge_sketch.sketch, thickness)

            # Add three mounting holes
            # Hole X position: from outer edge (negative X) moving inward
            hole_x = segment['position']['x'] - (segment['width'] / 2) + hole_frame_position
            # Three holes: bottom edge, center, top edge
            hole_y_bottom = segment['position']['y'] - (segment['length'] / 2) + hole_edge_offset
            hole_y_center = segment['position']['y']
            hole_y_top = segment['position']['y'] + (segment['length'] / 2) - hole_edge_offset

            with BuildSketch(Plane.XY.offset(segment['position']['z'])) as holes:
                with Locations((hole_x, hole_y_bottom), (hole_x, hole_y_center), (hole_x, hole_y_top)):
                    Circle(hole_diameter / 2)
            extrude(holes.sketch, thickness, mode=Mode.SUBTRACT)

            # Add clip profile on inside edge (right edge - facing panels)
            # Left side pieces use 0° Z rotation (original correct orientation)
            right_face = piece.faces().sort_by(Axis.X)[-1]
            right_edges = right_face.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)
            right_edge = right_edges[-1]

            edge_start = right_edge @ 0
            mirrored_clip = clip_profile_sketch.mirror(Plane.YZ)
            # Rotate 90° around X, no Z rotation needed
            rotation_location = Location((0, 0, 0), (90, 0, 0))
            position_location = Location(edge_start)
            combined_location = position_location * rotation_location
            positioned_clip = mirrored_clip.moved(combined_location)

            clip_extrusion = sweep(positioned_clip.faces()[0], path=right_edge)
            piece.part += clip_extrusion
        joiner_pieces.append(piece)

    # Right edge segments (inside edge is left - facing panels)
    for segment in joiner_layout['edges']['right']['segments']:
        print(f"  Right edge segment {segment['index'] + 1}/{joiner_layout['edges']['right']['num_segments']}")
        with BuildPart() as piece:
            with BuildSketch(Plane.XY.offset(segment['position']['z'])) as edge_sketch:
                with Locations((segment['position']['x'], segment['position']['y'])):
                    Rectangle(segment['width'], segment['length'])
            extrude(edge_sketch.sketch, thickness)

            # Get edge reference BEFORE making modifications
            left_face = piece.faces().sort_by(Axis.X)[0]
            left_edges = left_face.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)
            left_edge = left_edges[-1]

            # Add three mounting holes
            hole_x = segment['position']['x'] + (segment['width'] / 2) - hole_frame_position
            hole_y_bottom = segment['position']['y'] - (segment['length'] / 2) + hole_edge_offset
            hole_y_center = segment['position']['y']
            hole_y_top = segment['position']['y'] + (segment['length'] / 2) - hole_edge_offset

            with BuildSketch(Plane.XY.offset(segment['position']['z'])) as holes:
                with Locations((hole_x, hole_y_bottom), (hole_x, hole_y_center), (hole_x, hole_y_top)):
                    Circle(hole_diameter / 2)
            extrude(holes.sketch, thickness, mode=Mode.SUBTRACT)

            # Add clip profile on inside edge (left edge - facing panels)
            # Right side: mirror on YZ, then mirror along X axis, then rotate
            edge_start = left_edge @ 0
            mirrored_clip = clip_profile_sketch.mirror(Plane.YZ)
            # Additional mirror along X axis (mirror on XZ plane)
            mirrored_clip = mirrored_clip.mirror(Plane.XZ)
            # Rotate 90° around X, 0° around Y, 180° around Z
            rotation_location = Location((0, 0, 0), (90, 0, 180))
            position_location = Location(edge_start)
            combined_location = position_location * rotation_location
            positioned_clip = mirrored_clip.moved(combined_location)

            clip_extrusion = sweep(positioned_clip.faces()[0], path=left_edge)
            piece.part += clip_extrusion
        joiner_pieces.append(piece)

    # Create corner pieces with notches for panel overlap and mounting holes
    print("\nCreating corner pieces with notches and mounting holes...")
    corner_overlap = joiner_layout['corners']['overlap']

    # Hole positioning: hole_frame_position (existing_frame_width/2) from each outer edge
    # This aligns with the edge piece hole positions

    # Get clip thickness for extending corner clips
    profile_bbox = clip_profile_sketch.bounding_box()
    clip_thickness = profile_bbox.size.X

    for corner_name, corner_data in joiner_layout['corners']['pieces'].items():
        print(f"  {corner_name}")
        with BuildPart() as piece:
            # Create the main corner rectangle
            with BuildSketch(Plane.XY.offset(corner_data['position']['z'])) as corner_sketch:
                with Locations((corner_data['position']['x'], corner_data['position']['y'])):
                    Rectangle(corner_data['size']['width'], corner_data['size']['height'])
            extrude(corner_sketch.sketch, thickness)

            # Add an L-shaped notch at the inner corner where it overlaps the panel edges
            # This creates clearance for the decorative panels

            # Add mounting hole at frame_width from both outer edges
            if corner_name == 'top_left':
                # Inner corner notch position (bottom-right of corner piece)
                notch_x = corner_data['position']['x'] + (corner_data['size']['width'] / 2) - (corner_overlap / 2)
                notch_y = corner_data['position']['y'] - (corner_data['size']['height'] / 2) + (corner_overlap / 2)
                with BuildSketch(Plane.XY.offset(corner_data['position']['z'])) as notch:
                    with Locations((notch_x, notch_y)):
                        Rectangle(corner_overlap, corner_overlap)
                extrude(notch.sketch, thickness, mode=Mode.SUBTRACT)

                # Add tiny clips for alignment (Horizontal facing Down, Vertical facing Right)
                notch_face_h = piece.faces().filter_by(lambda f: f.normal_at().dot(Vector(0, -1, 0)) > 0.99).sort_by(Axis.Y)[-1]
                h_edge = notch_face_h.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)[-1]
                # Sort points to identify left (p1) and right (p2)
                p1, p2 = sorted([h_edge.start_point(), h_edge.end_point()], key=lambda p: p.X)
                # Extend leftwards to close the corner gap
                path_h = Line(p1 - Vector(clip_thickness, 0, 0), p2)
                rotation_h = Location((0, 0, 0), (0, 0, 90)) * Location((0, 0, 0), (90, 0, 0))
                piece.part += sweep(clip_profile_sketch.moved(Location(path_h @ 0) * rotation_h).faces()[0], path=path_h)

                notch_face_v = piece.faces().filter_by(lambda f: f.normal_at().dot(Vector(1, 0, 0)) > 0.99).sort_by(Axis.X)[0]
                v_edge = notch_face_v.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)[-1]
                mirrored_clip_v = clip_profile_sketch.mirror(Plane.YZ)
                rotation_v = Location((0, 0, 0), (90, 0, 0))
                piece.part += sweep(mirrored_clip_v.moved(Location(v_edge @ 0) * rotation_v).faces()[0], path=v_edge)

                # Mounting holes: offset from the corner to avoid the mitre line
                min_x = corner_data['position']['x'] - (corner_data['size']['width'] / 2)
                max_y = corner_data['position']['y'] + (corner_data['size']['height'] / 2)
                hole_locs = [
                    (min_x + hole_edge_offset, max_y - hole_frame_position),
                    (min_x + hole_frame_position, max_y - hole_edge_offset)
                ]

            elif corner_name == 'top_right':
                # Inner corner notch position (bottom-left of corner piece)
                notch_x = corner_data['position']['x'] - (corner_data['size']['width'] / 2) + (corner_overlap / 2)
                notch_y = corner_data['position']['y'] - (corner_data['size']['height'] / 2) + (corner_overlap / 2)
                with BuildSketch(Plane.XY.offset(corner_data['position']['z'])) as notch:
                    with Locations((notch_x, notch_y)):
                        Rectangle(corner_overlap, corner_overlap)
                extrude(notch.sketch, thickness, mode=Mode.SUBTRACT)

                # Add tiny clips for alignment (Horizontal facing Down, Vertical facing Left)
                notch_face_h = piece.faces().filter_by(lambda f: f.normal_at().dot(Vector(0, -1, 0)) > 0.99).sort_by(Axis.Y)[-1]
                h_edge = notch_face_h.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)[-1]
                # Sort points to identify left (p1) and right (p2)
                p1, p2 = sorted([h_edge.start_point(), h_edge.end_point()], key=lambda p: p.X)
                # Extend rightwards to close the corner gap
                path_h = Line(p1, p2 + Vector(clip_thickness, 0, 0))
                rotation_h = Location((0, 0, 0), (0, 0, 90)) * Location((0, 0, 0), (90, 0, 0))
                piece.part += sweep(clip_profile_sketch.moved(Location(path_h @ 0) * rotation_h).faces()[0], path=path_h)

                notch_face_v = piece.faces().filter_by(lambda f: f.normal_at().dot(Vector(-1, 0, 0)) > 0.99).sort_by(Axis.X)[-1]
                v_edge = notch_face_v.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)[-1]
                mirrored_clip_v = clip_profile_sketch.mirror(Plane.YZ).mirror(Plane.XZ)
                rotation_v = Location((0, 0, 0), (90, 0, 180))
                piece.part += sweep(mirrored_clip_v.moved(Location(v_edge @ 0) * rotation_v).faces()[0], path=v_edge)

                # Mounting holes: offset from the corner to avoid the mitre line
                max_x = corner_data['position']['x'] + (corner_data['size']['width'] / 2)
                max_y = corner_data['position']['y'] + (corner_data['size']['height'] / 2)
                hole_locs = [
                    (max_x - hole_edge_offset, max_y - hole_frame_position),
                    (max_x - hole_frame_position, max_y - hole_edge_offset)
                ]

            elif corner_name == 'bottom_left':
                # Inner corner notch position (top-right of corner piece)
                notch_x = corner_data['position']['x'] + (corner_data['size']['width'] / 2) - (corner_overlap / 2)
                notch_y = corner_data['position']['y'] + (corner_data['size']['height'] / 2) - (corner_overlap / 2)
                with BuildSketch(Plane.XY.offset(corner_data['position']['z'])) as notch:
                    with Locations((notch_x, notch_y)):
                        Rectangle(corner_overlap, corner_overlap)
                extrude(notch.sketch, thickness, mode=Mode.SUBTRACT)

                # Add tiny clips for alignment (Horizontal facing Up, Vertical facing Right)
                notch_face_h = piece.faces().filter_by(lambda f: f.normal_at().dot(Vector(0, 1, 0)) > 0.99).sort_by(Axis.Y)[0]
                h_edge = notch_face_h.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)[-1]
                # Sort points to identify left (p1) and right (p2)
                p1, p2 = sorted([h_edge.start_point(), h_edge.end_point()], key=lambda p: p.X)
                # Extend leftwards to close the corner gap
                path_h = Line(p1 - Vector(clip_thickness, 0, 0), p2)
                rotation_h = Location((0, 0, 0), (0, 0, -90)) * Location((0, 0, 0), (90, 0, 0))
                piece.part += sweep(clip_profile_sketch.moved(Location(path_h @ 0) * rotation_h).faces()[0], path=path_h)

                notch_face_v = piece.faces().filter_by(lambda f: f.normal_at().dot(Vector(1, 0, 0)) > 0.99).sort_by(Axis.X)[0]
                v_edge = notch_face_v.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)[-1]
                mirrored_clip_v = clip_profile_sketch.mirror(Plane.YZ)
                rotation_v = Location((0, 0, 0), (90, 0, 0))
                piece.part += sweep(mirrored_clip_v.moved(Location(v_edge @ 0) * rotation_v).faces()[0], path=v_edge)

                # Mounting holes: offset from the corner to avoid the mitre line
                min_x = corner_data['position']['x'] - (corner_data['size']['width'] / 2)
                min_y = corner_data['position']['y'] - (corner_data['size']['height'] / 2)
                hole_locs = [
                    (min_x + hole_edge_offset, min_y + hole_frame_position),
                    (min_x + hole_frame_position, min_y + hole_edge_offset)
                ]

            elif corner_name == 'bottom_right':
                # Inner corner notch position (top-left of corner piece)
                notch_x = corner_data['position']['x'] - (corner_data['size']['width'] / 2) + (corner_overlap / 2)
                notch_y = corner_data['position']['y'] + (corner_data['size']['height'] / 2) - (corner_overlap / 2)
                with BuildSketch(Plane.XY.offset(corner_data['position']['z'])) as notch:
                    with Locations((notch_x, notch_y)):
                        Rectangle(corner_overlap, corner_overlap)
                extrude(notch.sketch, thickness, mode=Mode.SUBTRACT)

                # Add tiny clips for alignment (Horizontal facing Up, Vertical facing Left)
                notch_face_h = piece.faces().filter_by(lambda f: f.normal_at().dot(Vector(0, 1, 0)) > 0.99).sort_by(Axis.Y)[0]
                h_edge = notch_face_h.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)[-1]
                # Sort points to identify left (p1) and right (p2)
                p1, p2 = sorted([h_edge.start_point(), h_edge.end_point()], key=lambda p: p.X)
                # Extend rightwards to close the corner gap
                path_h = Line(p1, p2 + Vector(clip_thickness, 0, 0))
                rotation_h = Location((0, 0, 0), (0, 0, -90)) * Location((0, 0, 0), (90, 0, 0))
                piece.part += sweep(clip_profile_sketch.moved(Location(path_h @ 0) * rotation_h).faces()[0], path=path_h)

                notch_face_v = piece.faces().filter_by(lambda f: f.normal_at().dot(Vector(-1, 0, 0)) > 0.99).sort_by(Axis.X)[-1]
                v_edge = notch_face_v.edges().filter_by(GeomType.LINE).sort_by(Axis.Z)[-1]
                mirrored_clip_v = clip_profile_sketch.mirror(Plane.YZ).mirror(Plane.XZ)
                rotation_v = Location((0, 0, 0), (90, 0, 180))
                piece.part += sweep(mirrored_clip_v.moved(Location(v_edge @ 0) * rotation_v).faces()[0], path=v_edge)

                # Mounting holes: offset from the corner to avoid the mitre line
                max_x = corner_data['position']['x'] + (corner_data['size']['width'] / 2)
                min_y = corner_data['position']['y'] - (corner_data['size']['height'] / 2)
                hole_locs = [
                    (max_x - hole_edge_offset, min_y + hole_frame_position),
                    (max_x - hole_frame_position, min_y + hole_edge_offset)
                ]

            # Add the mounting holes
            with BuildSketch(Plane.XY.offset(corner_data['position']['z'])) as holes:
                with Locations(hole_locs):
                    Circle(hole_diameter / 2)
            extrude(holes.sketch, thickness, mode=Mode.SUBTRACT)

        joiner_pieces.append(piece)

    total_pieces = len(joiner_pieces)
    print(f"\n✓ Created {total_pieces} separate joiner pieces")

    return joiner_pieces
