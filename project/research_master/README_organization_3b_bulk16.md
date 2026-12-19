# 3-B Bulk16 source identification

This follow-up starts from the exact verified Bulk15 SQLite result. It checks unresolved
face-slot bindings against the original leaf and effective provider, UV regions against
their source measurement batches, and retained rules and projections against their
archived source definitions. A missing provider SHA in a reporting row is resolved
only when the pinned leaf lineage yields the exact provider path and the stored face
declaration fully agrees with the original definition.

## Restore the private checkpoint

Use Python with SQLite 3.55.0. Extract the private increment and verify its checksum list.

```sh
sha256sum -c SHA256SUMS.txt
python code/organize_3b_bulk16.py apply /path/to/bulk15.sqlite . --out /path/to/bulk16.sqlite
python code/organize_3b_bulk16.py verify /path/to/bulk15.sqlite . --out /path/to/bulk16.sqlite
```

The package records the two database hashes, original values and states for the
new identifications, pinned evidence references, and the remaining addresses and hold
reasons. Applying the package requires the exact Bulk15 database. Keep the Bulk15
increment and historical baseline backups to reconstruct it.

## Recreate the follow-up matches

Use the preserved Bulk15 evidence checkpoint (`--work`) and the verified Bulk15 SQLite.
The review reuses the original archived research records in SQLite and uses the
unresolved address decisions from the prior scan.

```sh
python organize_3b_bulk16.py review /path/to/bulk15.sqlite /scratch/bulk16 --work /scratch/bulk15-work.sqlite
python organize_3b_bulk16.py build /path/to/bulk15.sqlite /scratch/bulk16 --work /scratch/bulk15-work.sqlite --out /scratch/result.sqlite --baseline-manifest /path/to/bulk15/increment_manifest.json
```
