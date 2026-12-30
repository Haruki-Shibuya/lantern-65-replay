# Lantern 65 · Indoor drone design replay

A reproducible build of the indoor quadcopter in [Designing a Drone from Scratch with Codex](https://www.youtube.com/watch?v=lmYbIq5JTno). Explore the assembled aircraft, inspect the F405 board and repeat the geometry checks that caught a collision after every mounting hole lined up.

[**Download the interactive 3D viewer**](https://github.com/Haruki-Shibuya/lantern-65-replay/raw/refs/heads/main/viewer.html) · [**Download the design kit**](https://github.com/Haruki-Shibuya/lantern-65-replay/raw/refs/heads/main/Lantern-65.zip) · [Schematic](schematic.pdf) · [Airframe requirements](airframe-requirements.md)

![Rebuilt Lantern 65 with a teal frame, four motors, the F405 controller and an orange camera pod](preview.png)

Open the downloaded HTML file in a WebGL 2 browser. Drag to rotate and select **Exploded** to separate the five assemblies. The ZIP also contains a fully offline viewer at `Lantern-65/Aircraft/viewer.html`, with links to its STEP model and parts workbook. Extract the whole folder first.

## Follow the video

| Video | What to open inside the kit | What to look for |
| --- | --- | --- |
| [0:17 • Motor mount](https://youtu.be/lmYbIq5JTno?t=17) | `study/00-motor-seat.step` and `study/features/` | Three screws, shaft relief and wire exit. Four copies join the ribs and central spine. |
| [0:56 • Gyro](https://youtu.be/lmYbIq5JTno?t=56) | `Flight-controller/Exercise/` and `Gyro-interface/` under the same controller folder | Compare the open sheet with the five connected signals. Trace SPI clock from U1 pin 21 to U2 pin 13. |
| [1:35 • Board](https://youtu.be/lmYbIq5JTno?t=95) | `Flight-controller/Board/Whoop-F405-A.kicad_pro` | Compare placement, saved route and final layout. The 26 fitted devices share four copper layers with 399 track segments and 51 vias. |
| [2:57 • Fit](https://youtu.be/lmYbIq5JTno?t=177) | `study/results.json` and each revision’s `board.json` | Compare the reimported frame with all 41 solids in the populated KiCad export. |
| [3:22 • Assembly](https://youtu.be/lmYbIq5JTno?t=202) | `Aircraft/assembly.step`, `Aircraft/print/`, `Aircraft/reviews/` | Inspect the removable carrier, camera pod, battery, motor screws and three bed-oriented meshes. |
| [3:54 • Fabrication](https://youtu.be/lmYbIq5JTno?t=234) | `Flight-controller/fabrication/` and `Procurement/Lantern-65-BOM.xlsx` | Gerbers, two drill files, placement coordinates, 28 installed lines and 11 bench lines. |

## Where the frame changed

The 31 mm propeller can move 0.50 mm sideways in the test. It still needs 0.80 mm of clearance. The populated board needs 0.50 mm at its closest point. The 26-device workshop board stays at Z +6 mm through all five stages.

| Frame | Rotor gap | Board intersections | Closest board gap | Decision |
| --- | ---: | ---: | ---: | --- |
| Initial | 0.30 mm | 5 | 0 | Guard too close and too short |
| Wider and taller | 0.90 mm | 6 | 0 | Four corners and two resistors intersect |
| Four windows | 0.90 mm | 0 | 0.429 mm | Canopy posts too close |
| **Scalloped posts** | **0.90 mm** | **0** | **0.695 mm** | **Selected for the assembly** |
| Thinner guard experiment | 0.90 mm | 0 | 0.695 mm | Below the specified wall thickness |

The final question in the film was whether the guards could weigh less. Changing the wall from 1.30 to 1.10 mm reduces estimated frame mass from 7.975 g to 7.045 g at an assumed PA12 density of 0.93 g/cm³. All four wall checks reject the lighter part. Stiffness and impact performance remain open. See [measurements](results.json) and [editable frame geometry](frame.py).

**Why does the video show eight collisions?** The public [Studio exercise](https://github.com/openai/community-plugins/tree/a90599f63c069bc34bc3898c8c6ac907962a6961/docs/media/physical-engineering/lantern-65-studio/fit) reproduces eight overlaps totaling 1.06546 mm³ with a square bare board. It has a different frame and datum. Run `sh studio.sh` separately. The rounded board clears 0.558 mm and changes verdict when the limit moves from 0.50 to 0.60 mm. The released outline clears 1.600 mm.

## Reproduce the build

Run from a checkout. Python 3.10 or later is enough for the quick archive check. The full replay uses Apple silicon macOS, Python 3.14, uv, Git and Docker with a running engine. The first build fetches the pinned public archives and dependencies. KiCad 9.0.2 runs in network-disabled containers after image setup.

```sh
python3 check.py       # offline hashes, CAD reports, board checks and BOM
sh replay.sh           # new workshop build under build/take-*/
sh studio.sh           # independent eight-overlap example under build/studio-*/
```

Each replay writes a new folder. Set PE_RUNTIME to an existing compatible environment to reuse it. The [fetcher](fetch.py) pins the upstream commit and verifies each archive before extraction. [pcb.sh](pcb.sh) checks both gyro sheets, regenerates the board from the workshop sources and saved router sessions, then exports the regenerated design. [study.py](study.py) measures that new KiCad STEP against each frame. The complete aircraft replay uses the workshop's archived controller model to preserve the reference comparison.

The selected board passed ERC, DRC, connectivity and schematic parity checks. A separate alternate route violated the 0.30 mm edge rule twice at 0.2644 mm. Moving the shared corner 0.05 mm inward cleared both violations. The partial motor teaching sheet has incomplete power circuitry. Its findings are separate from the full controller checks.

## Five-board cost comparison

The generated BOM and placement file agree on 26 devices, 11 order codes and 130 placements for five boards. At the workshop’s November 28, 2026 snapshot, installed components alone total **$170.5950**. The [archived supplier cart](https://github.com/openai/community-plugins/tree/a90599f63c069bc34bc3898c8c6ac907962a6961/docs/media/physical-engineering/lantern-65#price-five-populated-controllers) showed **$293.45** after shipping and coupon, with tax unspecified. These figures describe different scopes and should not be added together. This replay makes no supplier submissions.

## Provenance and limits

This independent reproduction uses [Tony Loehr and OpenAI’s published workshop](https://github.com/openai/community-plugins/tree/a90599f63c069bc34bc3898c8c6ac907962a6961/docs/media/physical-engineering/lantern-65). The original generator, footprints, saved routes and mechanical recipe are reused. The revision controls, thinner-wall study, replay and cross-check scripts are included here. See [NOTICE](NOTICE) and [third-party credits](THIRD_PARTY_NOTICES.md).

The evidence covers digital geometry and electrical design rules. Purchased parts include simplified envelopes. Flexible leads, print variation, screw retention, electrical performance and flight still need hardware validation. The fabrication exports are for prototype review.
