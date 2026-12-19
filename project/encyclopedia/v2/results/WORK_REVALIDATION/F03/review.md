# F03-W · PARTIAL

Two Java block model JSONs, two original 64×64 RGBA pixel atlases, per-face UV sidecars and six Blender views for each prototype were generated. The inherited pinned TV001 renderer and F03 adapter were reused on Blender 4.3.2. Both models are static, one-cell display trials. Variant, rotation blockstate and collision behavior remain untested. The public package contains authored prototypes and camera evidence; original PZ pixels remain in their original repository and the separate private comparison.

| Prototype | Original view | Design trial | Direct inspection |
| --- | --- | --- | --- |
| Medium Table | carpentry_02/5, three visible leg portions and horizontal brown plank top with shadowed apron | Four legs, continuous four-piece apron at contacts and alternating strata on top. 14×13×14 design bounds. | Recognizable table silhouette, brown boards and separate legs, no exposed intersection at checked views. Texture is smoother and less distressed than the source. Compared with the historic 14×12×14 candidate afterward. Difference is an independent design choice, not a recovered measurement. |
| Washing Machine | appliances_laundry_01/4, pale cloth-washer casing with top lid, dark raised rear controls and gray base | Four cuboids with authored off-white/gray and small blue/orange control details. 12×15×12 design bounds. | The top-loading lid and colored control rail distinguish it from a plain white cabinet. Buttons and panel shape are simplified. The inherited iso camera sees the rear rail in front. A front-quarter camera and fill moved the controls to the back of the comparison. A second front-quarter render switched the horizontal camera side so the sloping panel follows the source orientation. The earlier camera render is preserved as front_quarter_initial.png. |

The original contact-sheet views were enlarged independently because their projection, source measurement and world-unit scale are unknown. Minecraft renders share 1.8 orthographic scale and 256×256 resolution. Their angles and look are inspected visually. Both sides of the models are rendered; the hidden sides of the original sprites remain UNKNOWN. UV continuity was assessed for the visible pattern and face transitions. Texture alignment is demonstrated in these static samples, with no validation of animated textures, UV rotation or arbitrary shapes.

| Assessment axis | State | Evidence |
| --- | --- | --- |
| Static mesh and UV | PASS (2/2) | 9 + 4 cuboids, 54 + 24 faces. Explicit 1:1 atlas-to-face units, zero volume overlaps, positive extents in one block and opaque mapped pixels. |
| Blender execution and rendered results | PASS for offline rendering | Six required camera outputs per object, two supplemental views. Readable alpha and visual inspections. |
| PZ visual identity | PARTIAL | Single-angle visible features captured. Exterior rear details and exact dimensions remain UNKNOWN; image scale is not calibrated. |
| Minecraft design | PARTIAL | Orthogonal block geometry and hand-authored pixels judged by the Work assessor. Visual lighting varies across orthographic views; original colors are uncalibrated. No game/independent design approval. |
| Blockbench | HOLD | Connector SSE 429. Cloud Blockbench Web 5.2.4 displayed WebGL initialization failure after reload; no editor, import, UV, export or round-trip evidence. |
| Minecraft runtime | HOLD | No provisioned game client/instance. No texture, transform, placement, collision or function evidence. |
| User acceptance | HOLD | No acceptance obtained. |

Prototype decisions use approved encyclopedia principles for units and conditional model separation. The precise model coordinates, pigmentation, dimensions, UV arrangement, shape of the washer, spatial camera/texture parameters and target semantics were authored from the original view and general modeling reasoning. Hidden joints and physical placements require further evidence. The previously published F03 model and design were opened only after initial design was locked. No production use is inferred.

## Reproduction

From project/encyclopedia/v2, run `python results/WORK_REVALIDATION/F03/make_prototypes.py` with Pillow. For each model, stage its JSON at `$stage/assets/f03/models/block/medium_table.json` and its PNG at `$stage/assets/f03/textures/block/medium_table.png` (the inherited renderer wrapper's fixed input names). Run `blender --background --factory-startup --threads 2 --python-exit-code 1 --python db/render_f03.py -- --renderer "$renderer" --input "$stage" --out "$out"`. Use TV001 `scripts/tv001/blender_batch.py` from b1fdd65483eb23b2b881a800eb1466529d427c63, blob 81c243c092b41e8a540cf0f70fe3634a9c1b3b0b. For the two additional angles run `blender --background --factory-startup --threads 2 --python-exit-code 1 --python results/WORK_REVALIDATION/F03/render_reference_views.py -- "$renderer"`. The original six renders and the extra comparison panes are separate evidence.
