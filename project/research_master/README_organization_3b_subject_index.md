# Shared subject index for 3-B

The index keeps the existing extraction rows, source bodies and per-round relationship
tables intact. The input is the exact Bulk17 SQLite database and its verified hold CSV.
The expected SQLite engine is 3.55.0.

The shared cache uses the existing source reader. Cached rows pass the existing Git-blob,
header and preserved-address checks. The first pass builds a catalogue of asset keys
and subject keys, then finds retained records with matching version, model leaf, provider,
element, face, blockstate condition or alternative, PNG, UV rectangle and measurement
scope. Source version, namespace and blob are parts of the keys. Native release and frame
contexts remain distinct. A relation requires an exact archived value at the original
address and an applicable observation. Conflicting observations at the same scoped
predicate are quarantined.

The second pass queries newly identified face links and groups just the affected
C-source census rows. It also cross-checks records with the retained native UV index
and resolves archived R10 item and particle observations by exact version and declaration.
The Bulk13 reconciliation verifies the two input address sets and rechecks static F3
interpretation scope against the retained model, geometry and first-frame records.
Ledger checkpoints record reviewed groups. The base DB is applied, fully verified and
independently replayed only for the integrated increment.

## Rebuild the subject index and decisions

Run the following from the research-master code directory. Use the complete private
Bulk17 package to obtain its original hold CSV.

```sh
python integrate_3b_index.py /data/bulk17.sqlite /scratch/subject.sqlite /data/bulk17/remaining_addresses.csv.gz
python reconcile_3b_bulk13.py /data/bulk17.sqlite /scratch/subject.sqlite /data/private/MC_Bulk13_Prechecked_Delta.zip /data/private/Bulk13_original_recovery_address_diff.json /data/private/recovered/increment.jsonl.gz /scratch/increment
python expand_3b_links.py /data/bulk17.sqlite /scratch/subject.sqlite
python benchmark_3b_subject_index.py independent /data/bulk17.sqlite /scratch
python benchmark_3b_subject_index.py shared /data/bulk17.sqlite /scratch
python checkpoint_3b_subject_index.py build /data/bulk17.sqlite /scratch/increment /scratch/result.sqlite --work /scratch/subject.sqlite
```

The benchmarks use the same four batches and retained probes. They measure those
batches and do not measure the elapsed time of unrelated prior complete runs.

## Apply and verify the integrated checkpoint

```sh
sha256sum -c SHA256SUMS.txt
python code/checkpoint_3b_subject_index.py apply /data/bulk17.sqlite . /data/updated.sqlite
python code/checkpoint_3b_subject_index.py verify /data/bulk17.sqlite . /data/updated.sqlite
```

Both processes check the original value, address, baseline and delta hashes, and the
stored result hash. The verify command also checks every old schema object and data page,
full integrity and foreign keys, the entire residual address partition and the held CSV.

The generated index and its evidence values are private. Public files contain the schema,
reproduction and validation source, measured aggregate metrics, and the assessment.
The index does not authorize progression beyond 3-B.
