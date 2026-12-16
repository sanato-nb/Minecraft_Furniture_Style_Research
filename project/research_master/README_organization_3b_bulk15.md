# 3-B Bulk15 source identification

The checkpoint covers the complete Bulk14 residual inventory of 318,212 positions.
The baseline is 3,223,089,152 bytes with SHA-256
`af7717d03db2d136f9c5122e680a0403cc35631c7e9c0fa4315659a2e1c3af55`.
Use a Python runtime with SQLite 3.55.0.

The scan compares retained models, provider chains, elements, face slots, UV coordinates,
blockstate conditions and alternative ordinals. It also checks PNG observations against
archived measurements and joins native study tables to matching exports by primary key.
The scan treats recorded rotation and seam conventions as source projections, with the
original scope carried through to each identification. No game or renderer is invoked.

## Rebuild from the private increment

From the extracted increment directory, verify its files before applying the delta.

```sh
sha256sum -c SHA256SUMS.txt
python code/checkpoint_3b_bulk15.py apply /path/to/bulk14.sqlite . /path/to/bulk15.sqlite
python code/checkpoint_3b_bulk15.py verify /path/to/bulk14.sqlite . /path/to/bulk15.sqlite
```

The application checks the input DB, the delta and the Git blobs in the manifest.
It checks the previous value and status for each candidate before adding the relationship.
The verification checks the result SHA-256, exact remaining partition, every applied
address and value, all preexisting schema definitions and all historical data pages.
It runs SQLite's full integrity and foreign-key checks.

## Rebuild the evidence decisions

Use a new scratch path with sufficient space for caches and two SQLite databases.
Run from the repository's `project/research_master` directory or the package's `code` directory.

```sh
python organize_3b_bulk15.py /path/to/bulk14.sqlite /scratch/bulk15.sqlite
python checkpoint_3b_bulk15.py build /path/to/bulk14.sqlite /scratch/increment /scratch/bulk15-result.sqlite --work /scratch/bulk15.sqlite
```

The working catalog saves every source independently. Run the same scan command to resume.
The native study and historical ledger checks can be repeated for known source IDs via
`--refresh`. Identifications depend on the exact match and the archived evidence present
at this baseline. Explicit historical gaps and estimates without a resolved subject
remain in the address-level residual ledger.

The original Bulk13 candidate archive was unavailable. Residual positions from its
source ledgers were reviewed independently. The candidate count difference alone does
not establish the set of missing addresses.

The private incremental archive contains the relationships, previous values and status,
source references, address-level residual ledger, source and contract counts, and receipts.
The public audit records aggregate verification and counts.
