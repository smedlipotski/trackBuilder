# trackBuilder

**Generate editable Formula 1 circuits, animated camera laps and a live telemetry HUD inside Cinema 4D.**

trackBuilder is an offline Python script for motion graphics and circuit visualisation. It creates track boundaries, a centreline and an estimated racing line for 19 historical circuit layouts. An optional camera rig follows the racing line using either an adjustable speed simulation or a fixed lap duration. Montreal also includes map-derived surroundings.

**Current version: 1.7.** The standalone entry point is [`F1_Circuit_Splines.py`](F1_Circuit_Splines.py).

## Quick start

1. Download this repository using **Code → Download ZIP**, then extract it.
2. Open Cinema 4D's **Script Manager**. You can find it through Commander (`Shift+C`).
3. In Script Manager, choose **File → Open**, select `F1_Circuit_Splines.py`, and click **Execute**.
4. Choose a circuit and set its size, rotation and plane.
5. Leave **Add simulated camera rig** checked to create the animated camera and HUD.
6. Click **Create splines**.
7. Activate the generated **Lap Camera** in the Object Manager and play or scrub the timeline.

For Montreal's environment, choose **Montreal** and enable **Montreal mapped surroundings**. For the HUD layout, set the project's render aspect ratio **before** creating the circuit.

The `.py` file contains the track and Montreal environment data. It can run by itself; no network connection, API key, pip installation or third-party plugin is needed at runtime. The separate data files are included for inspection, attribution and development.

## Requirements and validation status

- Cinema 4D with Python 3 and the classic `c4d` Python API.
- Native Text/MoText, Sweep and Extrude objects for the HUD, mini-map and environment.
- No specific minimum Cinema 4D release has been certified. Python helpers use `math.dist`, requiring Python 3.8 or newer.
- Standard/Physical materials are created. Redshift users should convert or replace them with suitable Redshift materials, including emissive HUD materials.

Earlier script versions were confirmed working by the user in Cinema 4D. The latest additions have automated numerical and API-test-double coverage, **not a completed native Cinema 4D render validation**. Font layout, framing, Extrude caps and renderer appearance should be checked in the application.

## Features

### Editable circuit geometry

Each circuit can generate separate closed splines for:

- Inner and outer track boundaries, reconstructed from source widths.
- Centreline.
- Minimum-curvature racing-line estimate.

Suzuka's figure-eight uses **Left** and **Right** boundary labels. All circuits are flat; Suzuka's bridge is not elevated. Splines are suitable for editing and animation; use a Sweep or other geometry to render the bare circuit curves.

| Dialog option | Behaviour |
| --- | --- |
| Circuit | Selects one of the 19 bundled historical layouts. |
| Longest dimension | Fits the circuit paths to this size in scene units after rotation; default 1200. |
| Rotation | Rotates all circuit paths together in their plane. |
| Plane | XZ for Top view; XY for Front view. |
| Smooth editable Bézier curves | Creates editable handles through source samples; disable for linear source polylines. |
| Layer checkboxes | Include edges, centreline and/or racing line. |
| Add simulated camera rig | Includes the racing line and creates the camera, simulation, HUD and mini-map. |
| Constant-mode lap seconds | Editable preset used when speed simulation is disabled on the created rig. |
| Montreal mapped surroundings | Adds the offline Montreal environment; has no effect for other circuits. |

Each run creates an independent circuit group. Existing scene rigs are not upgraded or replaced. Object creation is undoable; changes to timeline ranges remain after Undo.

### Animated camera rig

The generated null contains a camera child, a tangential **Align to Spline** tag linked to the racing line, and a Python expression controlling position.

The camera starts slightly elevated in local Y (`longest dimension × 0.0005`, or 0.6 units at the default size) and points 8° downward. Its local transforms remain editable. The HUD is parented to the camera, so it follows subsequent camera adjustments.

The expression runs at **Expression priority 0**, the camera rig's Align to Spline at **1**, and the mini-map marker's Align to Spline at **2**. Direct scene-time evaluation supports backwards scrubbing and subframe sampling.

### Adjustable speed simulation

Select **Camera Rig → User Data** to tune performance:

| Control | Default | Meaning |
| --- | --- | --- |
| Use speed simulation | On | Enables the computed speed profile. |
| Top speed | 330 km/h | Hard speed ceiling. |
| Acceleration limit | 0.8 G | Forward acceleration limit. |
| Braking limit | 3 G | Deceleration limit; higher values allow later braking. |
| Cornering grip | 2.5 G | Lateral acceleration limit used to estimate corner speeds. |
| Start frame | 0 | First frame of the flying lap. |
| Loop laps | Off | Repeats complete laps when enabled. |
| Calculated lap seconds | Output | Lap duration produced by the selected simulation settings. |
| Speed km/h | Output | Current simulated speed. |
| Simulation status | Output | Current mode or an invalid-setting explanation. |

The script samples the racing curve, estimates curvature, limits corner speeds, then propagates acceleration forward and braking backward around the entire closed lap. A cached time-to-distance table drives the camera. Curvature is estimated at roughly 4 m intervals with a roughly 24 m measurement window to reduce point-level noise.

This is a **flying lap**: the camera starts at the speed permitted at the first sample. With looping off, it freezes after one lap; that final stop is not physically simulated. With looping on, speed constraints continue across the lap seam.

Performance controls must be positive and finite. Changing one rebuilds the speed table at the next evaluation. While paused, move the playhead to refresh. Keep the controls fixed during a shot: animating them changes the mapping for the entire lap and can cause position jumps.

The simulated lap time is calculated rather than forced to match the record. To return to fixed-duration motion, disable **Use speed simulation** and set **Constant-mode lap seconds**.

### Live camera HUD

The HUD uses **native Text objects with depth zero**, with no separate Text Spline/Extrude pairs. It shows:

- Track name and location.
- Speed in km/h.
- Estimated gear and corner number, explicitly marked `EST.`.
- Signed longitudinal G, lateral G magnitude and combined G magnitude.
- Green **ACCEL** and red **BRAKE** indicators.

Gear uses seven editable speed thresholds for gears 1–8: `80,115,150,185,220,260,300` km/h. This is a display estimate, with no RPM or gearbox model. Corner numbers come from detected bends in spline order and **do not correspond to official F1 numbering**. Adjacent bends may merge or split.

G-force comes from the simulated speed and baked curvature. Combined G is the magnitude of longitudinal and lateral acceleration; it excludes the static vertical 1 G of gravity. The lights indicate net acceleration/deceleration, not measured throttle or brake pedal inputs.

The layout places the title at top left, speed and gear at bottom left, G/corner readouts beneath, and the indicators at bottom right. Layout is calculated from render width, height and pixel aspect at creation. Text sizes, fonts and positions remain editable. If the lens or render aspect changes later, reposition/scale the HUD or recreate the rig.

Toggle **Show camera HUD** on the rig to hide it. Preserve `HUD_` object names and the generated material links for live updates. The overlay is scene geometry: occlusion, depth of field and motion blur can affect it. Use a separate pass or renderer visibility settings when a clean composite is needed.

### Mini-map

A miniature copy of the racing line sits at top right. An orange sphere marks the car's position. Both the full-size camera rig and the marker receive the same progress value, including during simulation, fixed-duration playback, backwards scrubbing and looping.

Move or scale **Mini map | Move or scale freely** to change placement and size. Adjust the **Line thickness** circle or **Live car** sphere radius to change their appearance. The map respects the chosen circuit rotation; it is not guaranteed to be north-up.

### Montreal surroundings

The Montreal option adds an offline map-derived environment, registered to the circuit with an approximately **1.47 m RMS centreline residual**. It shares the circuit's translation, rotation and scale.

| Layer | Included data |
| --- | --- |
| Land | 2 island outlines, including Île Notre-Dame. |
| Water | 10 mapped polygons plus an illustrative St Lawrence water base. |
| Parkland | 168 park/vegetation polygons. |
| Roads | 752 road/path ways rendered as flat ribbons with generic widths. |
| Buildings | 223 simplified extruded footprints. |
| Circuit | Asphalt ribbon using the bundled track-width estimates. |

Only **2 buildings have explicit mapped heights** in this extract. The other 221 heights are inferred from floor counts or a 7 m fallback and labelled as estimated. Buildings have no detailed facades or roofs; landmarks are not architectural reconstructions. Bridges are not elevated.

The environment uses **flat ground**, with small layer offsets to avoid surface overlap. It has no measured terrain elevations, satellite textures or tree scatter. Buildings and paths are filtered to roughly 650 m from sampled circuit points within a fixed island-area extract. Some multipolygon features are omitted.

![Montreal geographic alignment and environment QA plot](Montreal_Environment_Preview.png)

*This is a 2D QA plot of the source data and circuit alignment, not a Cinema 4D render.*

## Included circuits

Austin, Budapest, Catalunya, Hockenheim, Melbourne, MexicoCity, Montreal, Monza, Sakhir, SaoPaulo, Sepang, Shanghai, Silverstone, Sochi, Spa, Spielberg, Suzuka, YasMarina and Zandvoort.

These are historical source configurations, not a current-season calendar. Several predate major revisions. Monaco, Baku, Jeddah, Miami and Las Vegas are not included.

## Accuracy and limitations

- Track widths are satellite-derived estimates; centre coordinates are smoothed OpenStreetMap-derived points. Fine chicanes and kerb details can be softened.
- Racing lines are TUM minimum-curvature estimates, not measured F1 driver trajectories or vehicle-specific minimum-time solutions.
- The simulation has independent constant longitudinal and lateral limits. It omits combined tyre traction, speed-dependent aero, engine power curves, gears, DRS, tyre wear, elevation, banking and weather.
- The metre-based physical model is baked when the circuit is created, independently of its display scale. Scaling the whole scene changes the graphic size, not the reported real-track speed.
- Editing spline points, handles or links afterwards does not rebuild the physics or mini-map. Recreate the circuit after geometry changes. Keep the racing line's interpolation set to Uniform.
- Lap-record presets are offline references checked in October 2026. Some use historical configurations; Zandvoort's newer F1 record is only a timing reference for the older bundled layout. See [`Lap_Record_Sources.json`](Lap_Record_Sources.json).
- Start points need not correspond to official start/finish lines.

## Timeline and troubleshooting

At creation, the project and preview end times extend to fit one simulated lap, rounded up to a whole frame. Longer existing ranges are retained. After changing performance, start frame or FPS, adjust the timeline manually if needed:

```text
end frame >= ceil(start frame + calculated lap seconds × FPS)
```

| Symptom | Check |
| --- | --- |
| Cannot find the circuit | Select its root null and use Frame Selected (`S` in the viewport). |
| HUD not visible | Activate Lap Camera and enable Show camera HUD. Check render aspect, clipping and occluding geometry. |
| Motion stops before the lap ends | Extend the timeline to the calculated duration. |
| CHECK SETTINGS / no motion | Use positive performance limits and seven increasing positive gear thresholds. |
| Colours/materials render incorrectly in Redshift | Convert or replace the standard C4D materials, keeping live HUD material links valid. |
| Geometry changed but timing/map did not | Recreate the circuit to rebuild the baked model. |
| Want a simpler Montreal scene | Hide Land, Park, Water, Building, Road or Track folders independently. |

## Repository contents

| Path | Purpose |
| --- | --- |
| `F1_Circuit_Splines.py` | Self-contained Cinema 4D entry point, with embedded offline data. |
| `source_data/tracks/*.csv` | Original centreline coordinates and left/right widths, in metres. |
| `source_data/racelines/*.csv` | Original minimum-curvature racing lines, in metres. |
| `source_data/UPSTREAM_README.md` | TUM's original data description and attribution. |
| `Montreal_Environment_Data.json` | Derived map database in local circuit coordinates. |
| `Montreal_Alignment.json` | Geographic projection and registration parameters. |
| `Montreal_Environment_Preview.png` | 2D geographic QA preview. |
| `Lap_Record_Sources.json` | Offline timing presets, credits and source URLs. |
| `docs/USER_GUIDE.txt` | Detailed versioned user guide. |
| `tests/` | Numerical and C4D API-test-double checks. |
| `tools/build_release.py` | Validates embedded data and creates a distributable ZIP. |
| `LICENSE`, `GPL3.txt`, `DATA_LICENSE_LGPL3.txt`, `NOTICE.md` | Code/data licences and attribution. |

## Development and checks

The test harnesses use Python's standard library and lightweight test doubles for the C4D API. They verify calculations and object configuration; they cannot verify actual Cinema 4D evaluation, native fonts, cap geometry or rendering.

Run from the repository root:

```bash
python3 tests/test_runtime.py
python3 tests/test_environment.py
python3 tools/build_release.py
```

The runtime checks cover all 19 circuits, acceleration/braking/grip constraints, cyclic continuity, parameter sensitivity, time-distance derivatives, FPS independence, caching, invalid settings, camera/HUD/mini-map configuration and scrubbing. Environment checks verify feature counts, finite coordinates and exact planar alignment across rotations and both planes.

`build_release.py` writes `dist/F1_Circuit_Splines.zip`. The main script is the current implementation source; its embedded runtime strings execute inside generated Python tags. Changing the script affects newly created rigs. Existing scene tags retain their previously generated code.

## Data sources, licences and attribution

**Importer and simulation code:** supplied under LGPL-3.0; see [LICENSE](LICENSE) and [GPL3.txt](GPL3.txt).

**Circuit data:** [TUMFTM/racetrack-database](https://github.com/TUMFTM/racetrack-database), revision `e59595d1f3573b30d1ded6a08984935b957688e0`, distributed under LGPL-3.0. The upstream data uses OpenStreetMap-derived centre coordinates and satellite-derived widths. Original CSVs and the upstream README are retained.

**Montreal environment:** © OpenStreetMap contributors, distributed as a derived database under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). See [OpenStreetMap attribution requirements](https://www.openstreetmap.org/copyright). Retain the appropriate attribution when sharing the database or works based on it. The map database's ODbL terms are distinct from the code's LGPL terms.

**Timing presets:** source URLs and driver/year references are provided in `Lap_Record_Sources.json`.

This is an independent visualisation project and is not affiliated with Formula 1, the FIA, circuit operators or Maxon. The software and data are supplied without warranty.
