# 3-D pass 6 — raw UV crop and usage observation equivalence

## Scope and decision
Partial reversible semantic sidecar. Exact Bulk11 extraction, final 3-C literal map, deferred database and semantic maps 1–5 matched recorded SHA-256. Reused historical relation/checked index, not rebuilt or independently rehashed. All selected original column names and extraction roles checked. Exact Bulk19 master restoration/integration still pending (SQLite 3.46.1 vs original 3.55.0); no 3-E work.

Read the pinned entry02 measure_uv.py (dfbfba38cf20e6a7959fa96d0c1cade7e1f77666), entry01 measure.py (d05e36835a3f303a6881f29bb60f4c25a666a912) and entry04 build_handoff.py. Entry02 crops source rectangles using entry01 floor/ceil coordinates and pixel_metrics. Same unrotated crop is not equivalent to same UV orientation or same model application. Compared pinned texture identity (source, version, resource, path, hash algorithm/hash), frame dimensions and index, raw pixel box, all five metrics and archived RGBA SHA-256. Exact rational UV arithmetic, bounds and alpha count partition verified. All 29,957 region rows checked; 24,874 physical crop scopes, zero conflicting crop metric tuples. Chair and full PNG measurements included only if exact crop counterpart and all archived values/hash match. No fresh PNG byte hashing, new pixel measurement, cross-frame or cross-texture equivalence, or rendered equality claimed.

UV population groups preserve ordered UV; repeated UV coordinates and face-use counts across frames are frame-independent assertions, not frame-pixel measurements. F handoff and entry01/02 static effective-face counts refer to the same F population. No forced equivalence or previous-group expansion.

## Results
| Family | Additional redundant assertions |
|---|---:|
| Raw source crop | 46,355 |
| Texture UV population | 4,358 |
| F effective-face population | 4,167 |
| Total | 54,880 |

265,121 new reviewed positions: 91,211 merged anchors, 169,204 single logical scopes kept separate, 4,698 without exact retained crop counterpart and 8 unverified texture population positions kept separate. 36,331 groups / 91,211 distinct original anchors and 3-C representatives. Complete inclusion of literal groups required. Direct raw archived values checked against group value, canonical membership verified, full output SQLite integrity and FK checks passed. Prior reviewed-address overlap, prior representative overlap, held overlap and original deletion all zero. No independent full replay claimed.

Cumulative distinct reviewed 1,526,153 / 3,651,774 (41.7921% address coverage, not global semantic completion). 3-D cumulative reduction 647,376; combined 3-C/3-D reduction 702,000; resulting logical assertion count 2,949,774. Original addresses and evidence retained; 163,773 held addresses unchanged. These are sidecar counts, not an integrated rewritten master DB.

## Private checkpoint
MC_3D_UV_Crop_Pass6.zip (20,895,652 bytes), SHA-256 bb153991d92ea628e39a5c2417c2c996ff4738c7dd5073ee7dc56c3e3b65c6d8. ZIP test and all internal member SHA-256 checks passed. Includes 3d_uv_crop.sqlite (125,194,240 bytes, SHA-256 fefe18b00556e10cd217afcbe5d813e3ce34f5e3a54c92580621a5d7272cf5e8), pass6.py, audit.json, README.md, run log and checksums. Earlier private checkpoints and backup chain required. No private data uploaded.

Next: investigate remaining high-volume contracts, including D normalized rotations/selection (distinct predicates unless proven), C effective geometry, vanilla coverage geometry, JSON model/face projections and earlier research lineage. Original research, official encyclopedia and main unchanged.
