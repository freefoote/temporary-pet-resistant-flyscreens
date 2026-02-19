def calculate_optimal_panel_size(area_width, area_height, min_size, max_size, step=1.0):
    """
    Calculate the optimal square panel size to fill a rectangular area.

    This uses a very simple iterative algorithm; but it's efficient enough
    for our purposes.

    Args:
        area_width: Available width in mm
        area_height: Available height in mm
        min_size: Minimum square panel size in mm
        max_size: Maximum square panel size in mm
        step: Size increment to test (default 1.0mm for precision)

    Returns:
        dict containing:
            - panel_size: Optimal square panel dimension
            - panels_horizontal: Number of panels that fit horizontally
            - panels_vertical: Number of panels that fit vertically
            - total_panels: Total number of panels
            - coverage_percent: Percentage of area covered
            - total_width: Total width covered by panels
            - total_height: Total height covered by panels
    """
    best_result = None
    best_coverage = 0

    # Test each possible panel size
    size = min_size
    while size <= max_size:
        # Calculate how many panels fit in each direction
        panels_h = int(area_width / size)
        panels_v = int(area_height / size)

        if panels_h > 0 and panels_v > 0:
            # Calculate coverage
            total_width = panels_h * size
            total_height = panels_v * size
            covered_area = total_width * total_height
            total_area = area_width * area_height
            coverage = (covered_area / total_area) * 100

            # Check if this is better than previous best
            if coverage > best_coverage:
                best_coverage = coverage
                best_result = {
                    'panel_size': size,
                    'panels_horizontal': panels_h,
                    'panels_vertical': panels_v,
                    'total_panels': panels_h * panels_v,
                    'coverage_percent': coverage,
                    'total_width': total_width,
                    'total_height': total_height
                }

        size += step

    return best_result
