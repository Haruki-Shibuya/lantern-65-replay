"""Adapted from OpenAI / Tony Loehr's Apache-2.0 Lantern 65 aero_frame.py.
Changes: expose pocket and scallop revisions, guard wall and a motor-seat export.
The installed coordinate system and all dimensions in mm follow the workshop.
"""
from math import cos, radians, sin, sqrt, hypot
from pathlib import Path
import build123d as bd

STATION = 65 / (2 * sqrt(2))
CENTRES = [(sx * STATION, sy * STATION) for sy in (1, -1) for sx in (-1, 1)]
FC_AXIS = 18.3848
BASE = -1.5
NOMINAL_GAP = 0.80
ACCEPTED_GAP = 1.40  # 0.50 mm installation allowance leaves 0.90 mm.


def cyl(x, y, bottom, radius, height):
    return bd.Pos(x, y, bottom) * bd.Cylinder(radius, height, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def beam(start, end, root_width, tip_width):
    """A tapered flat web sharing the motor seating plane at Z=0."""
    x, y = start
    X, Y = end
    length = hypot(X-x, Y-y)
    normal = (-(Y-y)/length, (X-x)/length)
    corners = [(a + normal[0]*width/2, b + normal[1]*width/2)
               for a, b, width in [(x,y,root_width), (X,Y,tip_width), (X,Y,-tip_width), (x,y,-root_width)]]
    section = bd.Polygon(*corners, align=None)
    return bd.Pos(0, 0, BASE) * bd.extrude(section, amount=-BASE, dir=(0,0,1))


def motor_drills(x, y):
    cut = [cyl(x, y, -2, 1.35, 3)]  # Shaft/bearing relief through motor pad
    # 3 × M1.4 equispaced on Ø6.6 PCD per BETAFPV 0702 II motor specifications.
    # https://betafpv.com/products/0702-ii-brushless-motors
    for angle in (90,210,330):
        alpha = radians(angle)
        cut.append(cyl(x + 3.30*cos(alpha), y + 3.30*sin(alpha), -2, .775, 3))
    # U-shaped open cable exit facing -Y, clear of the three tapped motor lugs.
    cut += [cyl(x, y-3.55, -2, .85, 3), bd.Pos(x,y-5.0,-.5) * bd.Box(1.70, 2.90, 3)]
    return cut


def arch_ring(bore_radius, rim_top, wall):
    """A bed-contacting wall punctuated by twelve 45-degree roofed openings."""
    outer = bore_radius + wall
    height = rim_top-BASE
    ring = cyl(0,0,BASE,outer,height) - cyl(0,0,BASE-.1,bore_radius,height+.20)
    # Mid-plane of the punch is XZ; Y is radial at the first opening.
    window = bd.Plane.XZ * bd.Polygon((-2.6,-1.7), (2.6,-1.7), (2.6,2.1), (0,4.7), (-2.6,2.1), align=None)
    punch = bd.Pos(0,bore_radius-1,0) * bd.extrude(window, amount=5, dir=(0,1,0))
    return ring.cut(*(bd.Rot(0,0,angle)*punch for angle in range(0,360,30)))


def frame_parts(revised, windows, scallop, wall):
    gap = ACCEPTED_GAP if revised else NOMINAL_GAP
    rim_top = 12.65 if revised else 10.20
    canopy_x = 2.40 if revised else 3.50
    seats, webs, bosses, holes = [], [], [], []
    fc = [(FC_AXIS,0), (0,FC_AXIS), (-FC_AXIS,0), (0,-FC_AXIS)]
    # A diamond spine connects all four FC pillars; crossed tapered booms feed the motor seats.
    for i,p in enumerate(fc):
        webs.append(beam(p, fc[(i+1)%4], 2.7, 2.7))
        bosses.append(cyl(*p, BASE, 2.15, 5.50))
        holes.append(cyl(*p, .10, .625, 4.1))
    for x in (-10,10):
        for y in (-12,12):
            bosses.append(cyl(x,y,BASE,2.00,3.30))
            webs.append(beam((x*.80,y*.80),(x,y),2.8,3.5))
            holes.append(cyl(x,y,BASE-.20,.675,3.00))
    for x in (-canopy_x,canopy_x):
        canopy_post = cyl(x,-22,BASE,1.70,12.00)
        if revised and scallop:
            # A local scallop follows the outer nose of the F405 laminate. Keep
            # the canopy seating face, axis and tapping pilot at full height.
            canopy_post = canopy_post.cut(cyl(0,-FC_AXIS,4.90,3.00,3.20))
        bosses.append(canopy_post)
        webs.append(beam((0,-FC_AXIS),(x,-22),3.6,3.2))
        holes.append(cyl(x,-22,6.60,.675,4.10))
    cage = arch_ring(15.50+gap,rim_top,wall)
    ducts = []
    for x,y in CENTRES:
        seats.append(cyl(x,y,BASE,5.10,1.50))
        webs.append(beam((0,0),(x,y),4.6,3.10))
        # The three tangent-offset ribs meet the feet between the arch windows.
        for angle in (15,135,255):
            a=radians(angle)
            tip=15.5+gap+.72
            webs.append(beam((x+3.8*cos(a), y+3.8*sin(a)), (x+tip*cos(a),y+tip*sin(a)), 2.1,1.90))
        holes.extend(motor_drills(x,y))
        installed_cage = bd.Pos(x,y,0)*cage
        if revised and windows:
            # Clear the populated F405 corners below the propeller band. Each mirrored
            # pocket spans |X| and |Y| 5.5..15.5, Z4.90..8.10, leaving the upper hoop intact.
            pocket = bd.Pos(10.50 * (1 if x>0 else -1),
                            10.50 * (1 if y>0 else -1), 6.50) * bd.Box(10, 10, 3.20)
            installed_cage = installed_cage.cut(pocket)
        ducts.append(installed_cage)
    return seats, webs+bosses, ducts, holes


def named(shape, label):
    shape.label=label
    return shape


def frame(revised=True, stages=None, *, windows=True, scallop=True, wall=1.30):
    seats, structure, ducts, drills = frame_parts(revised, windows, scallop, wall)
    # Perform all drilling after the unions so no rib can block a hole or exit.
    result = seats[0].fuse(*seats[1:], *structure, *ducts).cut(*drills).clean()
    assert len(result.solids()) == 1 and result.is_valid, 'Frame must be one valid solid'
    result = named(result, 'open_web_frame')
    if stages:
        path=Path(stages); path.mkdir(exist_ok=True, parents=True)
        axes=[named(cyl(x,y,BASE,.25,12),f'schematic_axis_{i}') for i,(x,y) in enumerate(CENTRES,1)]
        bd.export_step(bd.Compound(children=axes),path/'01-motor-axes-schematic.step')
        pads=[named(s.cut(*motor_drills(x,y)),f'drilled_motor_seat_{i}') for i,(s,(x,y)) in enumerate(zip(seats,CENTRES),1)]
        bd.export_step(bd.Compound(children=pads),path/'02-motor-plates-and-bores.step')
        booms=seats[0].fuse(*seats[1:],*structure).cut(*drills).clean()
        bd.export_step(named(booms,'drilled_seats_spine_booms_and_spokes'),path/'03-booms-and-spine.step')
        bd.export_step(result,path/'04-protective-ducts-installed.step')
    return result


def single_motor_mount():
    """Isolate the undisturbed motor plate before connecting the ribs."""
    return cyl(0, 0, BASE, 5.10, 1.50).cut(*motor_drills(0, 0))
