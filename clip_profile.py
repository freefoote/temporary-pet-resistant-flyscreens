from build123d import *
from ocp_vscode import *

def clip_profile_half():

    # TODO: Get these from the parent.
    top_width = 1.6          # mm - top horizontal edge (changeable)
    right_height = 10.0       # mm - right vertical edge

    # To make it easier to follow, this is what we're making.
    # The numbered points line up with the points below.
    #       2 --- 3
    #         | |
    #         | |
    #         | |
    # (0,0) 1 --- 4

    with BuildSketch() as clip:
        with BuildLine() as profile:
            points = [
                (0, 0), # 1
                (0, right_height), # 2
                (top_width, right_height), # 3
                (top_width, 0), # 4
                (0, 0)
            ]
            Polyline(points)

        # Convert the closed line to a face
        make_face()

    return clip.sketch