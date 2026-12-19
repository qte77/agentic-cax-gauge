# M3 lead check (advisory)

On 2026-12-19 the owner asked the lead to check the M3 parts "yourself" with
the model's own reading of the renders. The scope is `dpette_handle` and every
part after it. Each check here is advisory. **It is not the owner's verdict**,
in line with `.claude/rules/verification-honesty.md` (the VLM annotates and
never gates). It is kept out of the counts in `bench/rubric.md`: its stop rule
and its decision rule use only the owner's answers in `bench/m3-review.csv`.
The owner reviews this list and then gives their own verdicts.

Method for each part:

- Look at the four committed renders in `site/m3/<part>/`.
- Count the mesh's separate bodies and through-holes. Bodies are connected
  components; through-holes are worked out from the Euler number.
- Compare the features the design source builds with what the mesh and the
  renders show.

The mesh is the file in `so101-biolab-automation/hardware/stl/`. It was matched
to the report by triangle count and bounding box. Mesh hashes are not available:
the M3 reports predate the mesh-hash field. No reason code is assigned here.
Where a source feature is missing, its cause is not determined unless stated.

## dpette_handle

Source `cad/dpette/dpette_handle.py` (`build_mount_bracket`). Mesh: 1056
triangles, bounding box 80 x 38 x 60 mm, matching the report.

- **Two bodies.** The main bracket is one body. The second is a loose strip,
  12.15 x 38 x 5 mm, at the left end of the top bar. The motor pocket is
  46.2 mm long in Y but the bar is only 38 mm deep, so the pocket cuts right
  through the bar and detaches the strip. The renders show it: the strip floats
  apart in the front and iso views.
- **Two of the four M3 horn-bolt holes remain.** The other two fall inside the
  motor pocket. The 20 mm bolt circle is centred on the bar (X = 0), but the
  motor and horn exit are at X = -15 mm. The top view shows the two remaining
  holes.
- **Features the source builds that the mesh lacks.** None of these show in the
  renders:
  - the 26 mm horn-exit hole;
  - the two M2 motor holes through the side wall (the right view is blank);
  - the 20.6 mm barrel bore, the pinch-bolt hole and the clamp split in the
    bottom bar.

  The mesh volume equals the three boxes minus the pocket and two M3 holes,
  to 0.1 mm³. Every cut the source makes after the pocket is missing. Whether
  the STL is older than the source or the build dropped those cuts is not
  determined.
- **Preflight reported this mesh as watertight.** That is true of each body.
  The preflight does not count bodies.

The reports skip the bbox check (no envelope was given), so each mesh's
bounding box was compared with the one printed on its renders instead.
Volumes were checked by arithmetic on the source's own parameters, or on a
0.1 mm voxel grid. The lead's scratch scripts are not committed. The sections
for the twelve parts after `dpette_handle` in `bench/m3-review.csv` were drafted by
helper agents. The lead re-ran the mesh probe on all twelve: body counts,
through-hole counts and volumes match. Where a helper opened only some
renders, its section says so.

"Nothing unexplained" or "no feature missing" below means only that the
renders, the probe and the arithmetic agree with the source text. It does not
mean the part is fit for its job: whether the source's design works was not
assessed.

## dpette_ejector_lever

Source: cad/dpette/dpette_multi_handle.py, build_ejector_lever(); 3516 triangles; bbox [-12,-12,-15] to [12,35,6] (24 x 47 x 21).

- One body, Euler -8, 5 through-holes, volume 3422.5 mm³.
- Source builds: horn disc dia 24 x 3 (z 0..3); centre bore dia 6; 4 M2 holes dia 2.2 on a 16 mm bolt circle (at (±8,0) and (0,±8)); arm 10 x 20 x 6 centred y=20 (y 10..30, z 0..6); finger 10 x 6 x 15 at y 27..33, z -12..3; cylindrical pad dia 10 x 3 at z -15..-12, y 25..35.
- Bbox follows from these: y max 30+5 = 35 (pad), z min -15, z max 6 (arm). Matches the probe bbox exactly.
- Through-holes: bore 1 + 4 M2 = 5. The M2 hole at (0,8) spans y 6.9..9.1 and the arm starts at y=10, so no hole is clipped. Matches the probe count.
- Volume: voxel computation of the horn (with bore and 4 holes), arm, finger and pad as a union gives 3422.8 mm³; probe 3422.5 (0.01 % apart). Horn alone is 1272.3 - 45.6 = 1226.8, and arm/finger/pad overlap the horn and each other.
- Renders (iso): disc with centre bore and four small holes, straight arm along +Y, finger dropping at the tip, pad beneath. All visible.
- Nothing in the renders that the source does not explain. The source docstring describes a 20 mm arm and 175 N force; the arm is 20 mm from y=10 and the contact point at y=30 is 30 mm from the horn centre (arithmetic on its own parameters). Not assessed further.

## dpette_multi_handle

Source: cad/dpette/dpette_multi_handle.py, build_dpette_multi_handle(); 4730 triangles; bbox [0,-21.3,-14] to [71.3,21.3,4] (71.3 x 42.6 x 18).

- One body, Euler -16, 9 through-holes, volume 20679.6 mm³.
- Source builds: plate 50 x 42 x 8 (x 0..50, z -4..4); 4 M3 holes dia 3.2 on a 20 mm bolt circle at 45/135/225/315 deg (centres (±7.07,±7.07)); shaft hole dia 14 at the origin; ring OD 42.6 x 18 high at x=50, z -14..4; bore dia 32.6 through plate and ring; split box 1.5 x 44.6 x 9 at x 49.25..50.75, z -13..-4; 2 pinch holes dia 3.2 along Y at x=42 and x=58, z=-5.
- Bbox: x max 50+21.3 = 71.3, y ±21.3, z -14..4. Matches. Note the plate is 42 wide and the ring 42.6, so the ring sticks out 0.3 mm each side in Y (seen in top view as small steps at the plate/ring junction).
- Horn end: the plate starts at x=0, which is the horn centre. Of the four M3 holes, the two with x = -7.07 fall wholly outside the plate (x -8.7..-5.5 vs plate x >= 0) and cut nothing. The dia 14 shaft hole is half outside, so it appears as a half-circle notch in the x=0 edge, not a hole. The top render shows two M3 holes and a semicircular notch, as the arithmetic says.
- Through-holes: bore 1 + 2 surviving M3 = 3. The remaining 6 come from the split slot and pinch holes. The split box passes through both ring walls in Y, leaving ring material above z=-4 and a 1 mm web at z -14..-13, so each wall gets a window (2). Each pinch hole passes through both walls (2 x 2 = 4). 3 + 2 + 4 = 9, equal to the probe count. This accounting is arithmetic on source parameters and fits the count, but the probe count alone cannot separate the three feature types.
- The split therefore does not separate the ring: it is a window through each wall with the top (z > -4) and a 1 mm bottom web still connecting both sides. Source comment says "bottom half only"; the box actually spans z -13..-4, i.e. the lower half minus the bottom millimetre.
- Volume: voxel union minus cuts gives 20678.8 mm³; probe 20679.6 (0.004 % apart).
- Renders: iso and top show the half notch, two holes, the ring bore, pinch hole openings and slot edges on the ring wall. All visible.
- No feature from the source is missing apart from the two M3 holes and half the shaft hole that fall outside the plate (source arithmetic). Nothing in the renders that the source does not explain.

## dpette_tip_release

Source: cad/dpette/dpette_tip_release.py, build_tip_release(); 2096 triangles; bbox [-50,-22.5,-2.5] to [50,22.5,77.5] (100 x 45 x 80).

- One body, Euler -8, 5 through-holes, volume 24923.0 mm³.
- Source builds: base 100 x 45 x 5 (z -2.5..2.5); waste slot 80 x 18 through; 4 M4 holes dia 4.2 at (±40,±14); arm 20 x 6 x 75 at y -22.5..-16.5, z 2.5..77.5; finger 12 x 15 x 5 at y -16.5..-1.5, z 72.5..77.5.
- Bbox matches (z max 2.5 + 75 = 77.5).
- Through-holes: slot 1 + 4 M4 = 5. M4 holes at y ±14 (11.9..16.1) lie outside the slot's y range (±9), so none is clipped. Matches.
- Volume: base 22500 - slot 7200 - 4 x π x 2.1² x 5 (277.1) = 15022.9; arm 20 x 6 x 75 = 9000; finger 12 x 15 x 5 = 900. The arm and the finger only touch faces at y=-16.5 and the arm and the base only at z=2.5, so no overlap to subtract. Total 24922.9; probe 24923.0.
- Renders (iso): plate with long rectangular slot, four holes, tall arm at the back edge, short finger cantilevered forward at the top. All visible, single body.
- Nothing unexplained in the renders. Finger and arm join along a face and the arm meets the base on a face; the probe reports one body.

## tip_ejection_post

Source: cad/dpette/tip_ejection_bar.py, build_tip_ejection_bar(); 4308 triangles; bbox [-30,-20,-28] to [30,20,65] (60 x 40 x 93). Renders are named tip_ejection_bar-*.png.

- Three bodies. Body 0 base plate (z -2..2, Euler -8, 5 through-holes, 7415.7 mm³); body 1 post (x,y ±4, z -28..32, 3014.7 mm³); body 2 cone tip (z 59..65, 232.1 mm³).
- Source builds: base 60 x 40 x 4; centre waste hole dia 25; 4 M4 holes dia 4.2 at (±20,±10); post cylinder dia 8 x 60 placed at z=2; cone (r 4 to r 3, height 6) placed at z=62.
- The post is detached from the base. The waste hole has radius 12.5 and the post radius 4 at the same centre (0,0), so the post sits inside the hole and touches no base material. The source comment says "offset from waste hole" but the position is (0,0).
- The post also runs below the base. build123d Cylinder is centred, so Pos(0,0,2) with height 60 spans z -28..32, not 2..62 (arithmetic on its own parameters). The probe bbox z -28..32 for body 1 agrees. The front render shows the post projecting below the plate.
- The cone is floating. It is placed at z=2+60=62 with height 6, so it spans 59..65, a 27 mm gap above the post top at 32 (probe body 2 z 59..65; visible in front and iso).
- Volume: base 9600 - π x 12.5² x 4 (1963.5) - 4 x π x 2.1² x 4 (221.7) = 7414.8, probe 7415.7. Post π x 16 x 60 = 3015.9, probe 3014.7. Cone π x 6/3 x (16+12+9) = 232.5, probe 232.1.
- Through-holes: body 0 has the waste hole + 4 M4 = 5, matching the probe. Bodies 1 and 2 have none, as expected for solid cylinders.
- Source defines GUSSET_HEIGHT and GUSSET_THICKNESS (20 and 3) but build_tip_ejection_bar() builds no gusset; none appears in the mesh or renders (the parameters are unused in the function).
- Cause of the post/cone placement is as stated above from the source's own arithmetic; the intended design height is not assessed here.

## plate_holder

Source cad/labware/plate_holder.py, `build_plate_holder`; 2028 triangles; bbox [-66.38,-45.24,0] to [66.38,45.24,11.61].

- Mesh matches report (2028 triangles) and the source's own arithmetic: outer 132.76 x 90.48 (inner 128.76 x 86.48 + 2 x 2.0 wall), wall height 14.35 x 0.6 = 8.61, top z = 3.0 + 8.61 = 11.61.
- Five bodies: one tray plus four free-standing pins (bodies 1-4, each bbox 3 x 3 x 5 mm, z 3.0 to 8.0, volume 35.3 each). Pin centres at (+-59.38, +-38.24), as the source computes (inner/2 - 5.0).
- The pins float. The source cuts the pocket as a 2.0 mm deep box under z = 3.0 (z 1.0 to 3.0), so the floor inside the walls is at z = 1.0. The pins start at z = 3.0 (BASE_THICKNESS), 2.0 mm above that floor. They touch nothing: they sit 3.5 mm inside the wall faces and 2 mm above the floor. The probe's separate bodies confirm it. In the iso render the pins look like short posts standing in the corners: the render does not show the gap, which comes from the probe and the source arithmetic; the front render shows only the tray silhouette.
- Volume: base ring + floor 132.76 x 90.48 x 3 - 128.76 x 86.48 x 2 = 13766.04; walls (132.76 x 90.48 - 128.76 x 86.48) x 8.61 = 7550.63; sum 21316.67 vs probe body 0 = 21316.7. Pins 4 x pi x 1.5^2 x 5 = 35.34 each vs 35.3. So tray = base, pocket and walls to 0.1 mm³; no other feature in the tray.
- Source features all present (pocket, walls, four pins). Nothing in the renders that the source does not explain. The tray has no through-holes (Euler 2 for every body).
- Source docstring says "alignment pins"; the pins are detached from the tray as built. Cause not determined beyond the z arithmetic above (pin base z = 3.0 vs floor z = 1.0).

## tip_rack_holder

Source cad/labware/tip_rack_holder.py, `build_tip_rack_holder`; 28 triangles; bbox [-63.5,-42.5,-1.5] to [63.5,42.5,11.5].

- Mesh matches report (28 triangles) and the source's arithmetic: outer 127.0 x 85.0 (122 + 1 + 4, 80 + 1 + 4); base box is centred on z = 0 (z -1.5 to 1.5), walls 10.0 mm above it, top z = 11.5.
- One body, Euler 2, no through-holes. Features: a 3.0 mm solid base and a 2.0 mm wall ring, 10.0 mm tall. The base has no pocket, no holes, no tip-grid features.
- Volume: 127 x 85 x 3 = 32385; walls (127 x 85 - 123 x 81) x 10 = 8320; sum 40705.0 = probe 40705.0 exactly. Mesh is exactly base + wall ring.
- Renders (iso) show a plain open tray, nothing else. Nothing visible that the source does not explain.
- Placement differs from plate_holder: this part straddles z = 0 (starts at -1.5) where plate_holder starts at z = 0. Stated as a fact about the source, not as a defect.
- The docstring says it "holds a standard 96-tip rack"; the geometry is a rectangular tray only. The 122 x 80 mm rack size is a source parameter marked "approximate".

## gripper_tips

Source cad/so101/gripper_tips.py, `build_gripper_tip`; 92 triangles; bbox [-10,-1.5,-12.5] to [10,1.5,12.5].

- Mesh matches report (92 triangles) and source: box 20 x 3 x 25 centred at the origin.
- One body, Euler 2, no through-holes. Five rectangular grooves, each 21 (x, wider than the 20 mm part, so open on both sides) x 0.8 deep x 1.5 wide, on the +Y face (y 0.7 to 1.5), at z = -8.33, -4.17, 0, 4.17, 8.33. The right and iso renders show five grooves on that face at that spacing.
- Volume: 20 x 3 x 25 = 1500; minus 5 x 20 x 0.8 x 1.5 = 120; = 1380.0 = probe 1380.0 exactly.
- The source comment says "Cut grip ridges", and the constants are named RIDGE_*; what the geometry has are cut grooves, not raised ridges. That is a wording fact only.
- Not in the geometry: FINGER_DEPTH (8.0) is defined but not used; the part is 3 mm thick, with no mounting features, holes or snap geometry for fitting to the SO-101 finger, though the docstring says it "adds soft grip surface to SO-101 stock gripper fingers". Nothing in the source builds such features. Cause not determined.
- Only one tip is built (function name and export say so); no second mirrored tip.

## pipette_mount

Source cad/so101/pipette_mount.py, `build_pipette_mount`; 2300 triangles; bbox [-18,-18,-2.5] to [18,18,47.5].

- Mesh matches report (2300 triangles) and source: plate 36 x 36 x 5 centred at z = 0 (z -2.5 to 2.5); clamp OD 28.6 (20 + 0.6 + 8), bore dia 20.6, 45 mm long, z 2.5 to 47.5.
- One body, Euler 2, no through-holes. The bore is cut from the clamp only, not from the plate, so it is blind: the plate closes its bottom. The top view shows the plate as a solid square seen through the bore.
- Split: 2.0 mm gap (|x| < 1), full length and across Y, so the ring is two halves. Top and iso renders show it at both sides of the ring. The halves touch each other nowhere; each joins the part only at the top face of the plate (z = 2.5).
- Volume arithmetic (numerical grid): plate 6480; ring pi(14.3^2 - 10.3^2) x 45 = 13910.8; split strip removes 15.98 mm² x 45 = 719.1; screw notches ~33.8; result ~19637.9 vs probe 19631.2 (0.03 % apart, within what a faceted mesh of the cylinders would give). Consistent with plate + split ring + screw notches and nothing else.
- Ejector cutout: box 12 (x) x 8 (y) x 18 (z), z 29.5 to 47.5, corner radius from the axis sqrt(6^2 + 4^2) = 7.2 mm, inside the 10.3 mm bore radius. The box lies entirely in the bore, so it removes nothing from the clamp. Not visible in any render. Matches the volume arithmetic above (not needed to reach 19631).
- Screw holes: two 3.2 mm cylinders at z = 13.75 and 31.75, axis along Y (Rot(90,0,0)), at x = 0. The axis lies parallel to and inside the split plane x = 0. The holes leave only shallow notches (|x| 1 to 1.6) in the faces of the split, visible in the iso render as small notches on the left split edge. No through-holes in the probe. A screw along Y in the split plane cannot pull the two halves together across the gap.
- Plate: no source operation cuts it, so no mounting holes. The docstring says it "attaches to the tool cone male base"; no bolt holes, tool-cone features or lugs exist in mesh or renders.
- Owner's recorded row (m3-review.csv, 2026-11-11): (1) ejector cutout removes nothing, (2) clamp screws run along Y parallel to the x = 0 split so cannot tighten it, (3) halves joined only by the plate, (4) plate has no bolt holes. The lead check read that row first; its observations above are consistent with the owner's four items (items 1, 2 and 3 coincide on arithmetic/geometry; item 4 on the source having no plate cut). One addition of mine: the bore is blind because the plate is not cut. Cause of the defects not determined.

## Tool changer: shared constants

Shared constants (tool_changer.py:36-57): CONE_ANGLE_DEG 10, CONE_HEIGHT 15, CONE_TOP_RADIUS 15,
CONE_BOTTOM_RADIUS = 15 - 15*tan(10 deg) = 15 - 2.6449 = 12.355, BASE_RADIUS 18, BASE_THICKNESS 5,
DOWEL 3.0 dia x 8, offset 10; MAGNET 5.0 dia x 3, offset 12; wrist M3 holes 3.2 dia on radius 9.

## tool_cone_gripper

Source tool_changer.py, build_male_cone() (exported via export_all line 134); 3918 triangles (report and probe agree); bbox [-18, -17.99, -12.5] to [18, 17.99, 15.5] = 36 x 36 x 28 mm, matches the render header.

- Mesh is byte-identical to tool_cone_pipette.stl (byte comparison). The source builds one male cone and exports it under four names (pipette, gripper, hook, male), so nothing tool-specific is in this mesh.
- One body, Euler -2, so 2 through-holes by the probe's formula. The source has no through-hole in the male cone. See the pocket bullet.
- Frustum: radii 12.355 - 0.3 = 12.055 at z -7.5 and 14.7 at z +7.5. Base plate R18 x 5 at z -12.5..-7.5. Both are visible in front, iso, right and top. The z range -12.5..15.5 matches the base underside and the pin tops (7.5 + 8).
- Two dowel pins, 2.8 dia (1.4 radius) x 8 at x = +/-10, rising from the cone top (z 7.5 to 15.5): visible in iso and front.
- Two magnet pockets, 5 dia x 3 deep at y = +/-12, z 4.5..7.5, cut from the cone top. The cone radius at z 4.5 is 12.055 + 9 x 0.1763 = 14.171, and the pocket's outer edge is y = 12 + 2.5 = 14.5. The cone radius reaches 14.5 only at z = 6.37. So below z 6.37 the pocket breaks out through the cone's sloped side wall, and above it a crescent at most 0.2 mm wide (14.7 - 14.5 at the top face) remains. The iso render shows both pockets with a small side window beneath each. Each window plus the thin crescent above it is a handle, which accounts for the probe's 2 "through-holes" (genus 2, one per pocket). By the source's own numbers, the pocket is not contained in the cone.
- Volume: frustum pi*15/3*(12.055^2 + 12.055*14.7 + 14.7^2) = 8460.7; base pi*18^2*5 = 5089.4; pins 2*pi*1.4^2*8 = 98.5; sum 13648.6. Pocket material removed (sampled, only the part inside the cone) 116.8 of a full 117.8. Expected 13531.8, probe 13520.3, difference 11.5 mm3 (0.09%). Not resolved by the probe; the arithmetic assumes ideal cylinders and cones and the mesh is tessellated. Cause not determined.
- Tool-specific geometry (gripper interface, any fastener holes in the base plate) is absent from mesh and renders. The source has none for this part. Cause not determined.

## tool_cone_pipette

Source tool_changer.py, build_male_cone() (export_all line 133); 3918 triangles (report and probe agree); bbox [-18, -17.99, -12.5] to [18, 17.99, 15.5] = 36 x 36 x 28 mm.

- Byte-identical to tool_cone_gripper.stl. Every bullet of the gripper section applies unchanged: same body count (1), Euler -2, volume 13520.3, same two pocket windows with 0.2 mm crescents, same pins.
- Nothing pipette-specific (e.g. a mount for the pipette body) is built; the source exports the same solid. Cause not determined.

## tool_cone_robot

Source tool_changer.py, build_robot_cone(); 1570 triangles (report and probe agree); bbox [-18, -17.99, -2.5] to [18, 17.99, 2.5] = 36 x 36 x 5 mm, matches the render header.

- One body, Euler 0, 1 through-hole, volume 1987.0. The renders (all four views) show a plain ring, R18 outside, with a large tapered opening and one small notch in the bore wall.
- The female cone cut is 15 mm tall (z -9.5..5.5) but the base is 5 mm thick (z -2.5..2.5). It therefore cuts completely through the plate: a tapered bore with radius 12.355 + 7 x 0.1763 = 13.589 at z -2.5 and 12.355 + 12 x 0.1763 = 14.471 at z +2.5. Wall left: 18 - 13.589 = 4.41 at the bottom and 18 - 14.471 = 3.53 at the top. The probe's single through-hole is this bore. There is no pocket floor, seat or stop.
- The four M3 holes (3.2 dia at radius 9, 45 deg offsets) reach radius 9 + 1.6 = 10.6, inside the 13.589 bore. They cut no material and are absent from mesh and renders. The ring has no fastening holes at all.
- The two dowel holes (3.0 dia at x = +/-10, reaching radius 11.5) lie inside the bore for the same reason (11.5 < 13.589). They cut no material and are absent.
- Two magnet pockets (5 dia x 3 at y = +/-12, z -2.5..0.5) extend to y 14.5, beyond the bore radius there (13.589..13.9), so each only nicks the bore wall. Sampled removed volume is 9.8 mm3 of 117.8 mm3 for two full pockets. One notch is visible in the iso render. They do not change the Euler number (not determinable from the probe by count alone; the volume does show it).
- Volume: plate pi*18^2*5 = 5089.4 minus frustum pi*5/3*(13.589^2 + 13.589*14.471 + 14.471^2) = 3093.1 gives 1996.3; minus 9.8 for the pocket nicks gives 1986.5. Probe 1987.0, difference 0.5 mm3. So the mesh equals plate minus through-bore minus pocket nicks, and the screw and dowel holes subtract nothing.
- Source says (docstring) it "mounts on SO-101 wrist". With no holes in the material and a 36 mm ring, nothing in the geometry provides a screw attachment. Cause not determined.

## tool_dock

Source tool_dock.py, build_tool_dock(); 3036 triangles (report and probe agree); bbox [-74, -24, -12.5] to [74, 24, 12.5] = 148 x 48 x 25 mm. Matches DOCK_LENGTH 50*2 + 38 + 10 = 148, DOCK_WIDTH 48, height 5 + 20 = 25. Render files are named tool_dock_3station-*.png.

- One body, Euler 2, 0 through-holes. Three round slots visible in iso, open at the top, with floors visible. (Only the iso render was inspected for the dock, gripper and robot cone; the other views were not opened.)
- Slots: 38 dia x 20 deep at x = -50, 0, +50, z -7.5..12.5, leaving a 5 mm floor. Walls: 24 - 19 = 5 mm at the sides, 74 - 69 = 5 mm at the ends, 50 - 38 = 12 mm between slots.
- Magnet pockets: 5 dia x 3 deep, z center -11, so z -12.5..-9.5. That is the underside of the dock, not the slot floor (floor top is z -7.5). Each is a blind pocket from below with 2 mm of floor above it (-9.5 to -7.5). The source comment says "at bottom of each slot". The pockets are not visible in the iso render (it does not show the underside; other views not opened); a blind pocket does not change Euler, so the probe cannot show them. Volume is the only evidence: box 177600 minus 3 slots (pi*19^2*20 = 22682.3 each) minus 3 pockets (58.9 each) = 109376.4. Probe 109404.7, difference 28.3 mm3 (0.026%); the pockets total only 176.7, so the volume alone cannot confirm them. Presence of the pockets: not determinable from the probe or renders.
- Mating with cones (arithmetic only): the slot is a straight cylinder, no taper. Cone base plate diameter 36 vs slot 38 gives 1.0 mm radial clearance (the source comment says "36mm + clearance"). Male cone base plate + cone = 5 + 15 = 20 mm equals SLOT_DEPTH 20, and the pins add 8 above that. Widest male cone diameter is 29.4. Nothing in the slot meets the cone taper.

## Cross-part mating arithmetic

- Taper: both cones use the same 10 deg profile, female r(h) = 12.355 + h*0.1763 and male r(h) = 12.055 + h*0.1763 for local height h, so at equal h the female is 0.30 mm larger in radius (0.6 mm in diameter) everywhere. Source-stated clearance is 0.3 and matches.
- Orientation: in both parts the wide end of the cone is at +z (build123d Cone bottom_radius is at -z). The male's free end (the end with the pins) is its wide end, radius 14.7, and its narrow end (12.055) is attached to the base plate. The female bore is 13.589 wide at -z and 14.471 at +z. The male free-end radius 14.7 exceeds the female's widest opening 14.471 by 0.229 mm and its narrow opening by 1.111 mm. So the male cannot enter the female with its free end leading, in either direction of travel. Entering the other way would need its base-plate end (R18) to pass a 14.471 opening, which also does not fit. This is arithmetic on the source's own parameters, not a statement about intent.
- Seat depth: the female bore is a 5 mm thick through-ring, while the male cone is 15 mm tall, so even with a correct taper the female has no depth to seat the cone.
- Dowels and holes: male pins at x = +/-10, 2.8 dia (clearance 0.1 radial to a 3.0 hole), but the robot cone has no dowel hole material (see above).
- Magnets: male pockets at y = +/-12, robot pockets at y = +/-12, same 5 x 3; they are at different z positions in their own parts' frames and the robot ones are only nicks. Whether they face each other in assembly is not determinable from the parts alone.
