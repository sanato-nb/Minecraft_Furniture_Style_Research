# 3-B closing evidence review

Bulk17 records the append-only checkpoint after four internal passes across the exact Bulk16 residual population.
The input is SQLite 3.55.0 and a 3,256,152,064-byte Bulk16 database with SHA-256
`19a8931793ac1c753523cc693ec0475317ec6510e068e7626bc0eb4c76cd3258`.

The passes use original paths, Git blob SHA values, primary keys, model lineages, rule and
alternative ordinals, retained pixel and UV measurements and exact source revisions.
Derived counts and values in the proof rules are checks of already recorded fields.
The rules preserve the declared source and runtime scope. They leave contradictory values and
explicit historical gaps in the residual ledger.

## Restore the increment

Use the private checkpoint ZIP and Python linked with SQLite 3.55.0.

```sh
sha256sum -c SHA256SUMS.txt
python code/checkpoint_3b_final.py apply /path/to/bulk16.sqlite . /path/to/bulk17.sqlite
python code/checkpoint_3b_final.py verify /path/to/bulk16.sqlite . /path/to/bulk17.sqlite
```

The application verifies the baseline SHA-256, every cited source blob, each accepted address,
the previous value and state, and the output SHA-256. Verification uses full SQLite integrity
and foreign-key checks and reconciles the addresses against the remaining ledger. It compares
the historical schema definitions and existing data pages.

## Rebuild the evidence decisions

Place the following scripts with the existing Bulk15/16 Python dependencies in
`project/research_master` or use the extracted increment's `code` directory.
The Bulk16 incremental package provides `remaining_addresses.csv.gz`, the starting hold ledger.

```sh
python organize_3b_final.py /path/to/bulk16.sqlite /scratch/review.sqlite /path/to/bulk16/remaining_addresses.csv.gz
python corroborate_3b_final.py /path/to/bulk16.sqlite /scratch/review.sqlite
python relink_3b_final.py /path/to/bulk16.sqlite /scratch/review.sqlite
python check_3b_frames.py /path/to/bulk16.sqlite /scratch/review.sqlite
python checkpoint_3b_final.py build /path/to/bulk16.sqlite /scratch/increment /scratch/result.sqlite --work /scratch/review.sqlite
```

Each review pass saves source-level checkpoints. Running the same command resumes that pass.
The historical audit reruns against the baseline and the extracted increments in order.

```sh
python audit_3b_history.py /path/to/bulk16.sqlite /scratch/history.json /path/to/13 /path/to/14 /path/to/15 /path/to/16
```

The historical audit checks the address structures of the older assignment ledgers
and exact archived values and relationships for the Bulk13–16 deltas. It marks differing
historical subject keys for review and preserves the original assignments.
The completion decision and its criteria are in the public assessment. The private checkpoint
contains the actual residual address ledger, field-level evidence requests and aggregate receipts.
