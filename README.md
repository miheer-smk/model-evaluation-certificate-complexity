# Model evaluation certificate complexity

Research handover for SELF-EDIT Paper 1, 14 December 2026. This is an evidence and reproducibility repository for collaborators, not a manuscript or publication clearance. Working title: *When Hindsight Overstates the Value of Early Stopping in Model Evaluation*.

## Start here
- [Evidence map and claims](EVIDENCE_MAP.md): precise results, proof obligations, and limitations.
- [Final independent review](reviews/SELF-EDIT_Paper1_Final_Review%281%29.pdf) and [mathematical proofs](reviews/SELF-EDIT_Paper1_Proofs%281%29.pdf).
- [Editable proof appendix](replay/astra_final/Mathematical_appendix.md), [original reviewer reproduction instructions](replay/astra_final/README.md), [coordinator proof checks](replay/coordinator/COORDINATOR_README.md).
- [Release scope](RELEASE_SCOPE.md): source rights, private materials, missing inputs and what not to claim.
- [Previous frozen public research snapshot](https://github.com/miheer-smk/Self-Edit/tree/438035a959c8a511515746fec163811095738575). The prior branch remains unchanged; `history/public_snapshot` contains the previously released overlay, not its inherited Git history. Its old README and claims are historical, superseded for the current direction.

## Reproduce final results (CPU)
Use Python 3.13.5 if possible (3.11+ for the replay). Keep assertions enabled. In an isolated environment install `requirements.txt`. From this repository root:

```sh
python -m pip install -r requirements.txt
python -B reproduce.py --out repro-output/final
```

The full run recomputes exact queue optima as well as the family, bound, approximation, audit and independent proof checks. `--quick` skips the expensive full queue optimum, not the other checks. Original ZIP inputs are immutable, not recompressed. The script checks the release manifest first, and writes logs and results into a fresh output directory. Audit float values use explicit relative/absolute tolerances; other JSON comparisons are exact. Python/NumPy/SymPy versions are recorded in `provenance/replay_environment.txt`. No checkpoint, GPU, model inference or network is required after the dependencies are available.

## Earlier development replay
`history/local_inputs` must contain the original S9A review ZIP (SHA-256 815cd27be5b73b9732060743de27d8f68c3401b80c102fb4c9ebe02912d4c5d1). The S8 draft is included in evidence/review_packages. Obtain a separate checkout of `https://github.com/jiashengsally/llm-regression-signals.git` at commit `ce974d7bedebe3b12af6ba354b0eebabc9d3dd28`. Then use:

```sh
python -B reproduce.py --out repro-output/history --quick --history --external-results /path/to/llm-regression-signals/results
```

The historical script checks source CSV hashes including CRLF normalization. The original three-archive S9A retrospective package contains further scripts and frozen results. Older evidence before S6 is catalogued in the historical public overlay. Some raw DOVE and blinded-review inputs were deliberately withheld by the earlier release policy. Do not claim those parts are fully portable from this repository alone.

## Rebuild original S9C paired rows from upstream source (CPU)
The source archive is 5,117,565,111 bytes. Download to a separate cache (not Git) from:
`https://huggingface.co/datasets/allenai/DataDecide-eval-instances/resolve/23f3b2e186ca6c39026e3efa00e4af397680c075/models/dclm-baseline.tar.gz`

At the same pinned revision obtain `requests/arc_challenge-requests.jsonl.gz` and `requests/boolq-requests.jsonl.gz`. Keep the original request manifest with them when available, or use the copy in provenance/ if supplied by the owner. Confirm the source archive SHA-256 `772d4cf75f058820e01809e1221cb7b710665a742309f8e66c70c072b7fcd87e`. Allow disk space for the compressed archive and temporary selected archives.

```sh
python -B verify_raw_datadecide.py --archive /path/to/dclm-baseline.tar.gz --requests /path/to/requests --out repro-output/raw_source.json
```

Create the output parent first. This new retrospective checker validates the outer archive, 12 selected nested byte identities, request keys and continuation lengths, stored raw argmax/correctness, old gap and ties, paired IDs and metadata, partitions, and all 26,652 saved pairs. It cannot independently recover ordered option text from stored prediction records or attest historical access chronology. The original frozen runner under replay/s9c records Windows absolute paths and should not be executed directly against another machine without adapting the paths. No new inference is needed. The raw checker needs actual source bytes; its full execution was not possible in the preparation environment. It is a release gate, not a new scientific experiment.

## Status
S9C practical thresholds **failed**. S10A/B/C/S11 are retrospective or theoretical; repeated orders share outcomes. The main claim is about exact certification and limits on attainable **label savings** under specified information models, not actual runtime, deployment safety or causal weight intervention effects. Human mathematical scrutiny, primary-source literature review and permissions remain necessary before submission or public redistribution.
