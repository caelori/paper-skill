# EPB regression benchmarks

Run either command from the repository root with Python 3.11 or later.

```sh
python evals/eval_suite.py
python evals/eval_suite.py --json
```

The first command prints a scorecard. The second emits one JSON object with
`passed`, `total`, and individual `checks`. Exit status is zero only when all
eight checks pass. Missing dependencies count as failures.

The runner uses the standard library. The plotting commands require Matplotlib,
NumPy, and Pillow. The PDF audit also requires PyMuPDF or pdfplumber with
PDFium. To run that audit in a separate environment, set `EPB_PDF_PYTHON` to
its Python executable. On Windows, the suite also checks for the bundled Codex
runtime when the active interpreter lacks PDF support.

## Acceptance criteria

1. The review scores at least 20 readiness points above the flawed draft, with
   zero detected cliches versus at least four.
2. The review passes corpus alignment with cited quantitative evidence. The
   flawed draft triggers an uncited quantitative claim.
3. Figure 1 and Table 1 match their references. The flawed draft has a dangling
   Figure 3 and an uncited Table 2 with a three-word caption.
4. All four corpus identifiers and their four DOIs pass offline verification.
5. Both demo formats receive Lancet PASS ratings of at least 90/100.
6. The red and green 96 DPI control triggers a resolution or colour finding
   and scores at least 20 points below the demo PNG.
7. The quota orchestrator reports five successful simulated transitions.
8. The plugin manifest declares the root descriptor and all nine skill paths.
   Each descriptor must exist.

Both manuscripts are test fixtures. The review draws on EPB-202, EPB-204,
EPB-218, and EPB-220 in `distillation/distillation_index.jsonl`. The flawed
draft contains deliberately unsupported estimates. The suite makes no live
citation or model requests. It removes generated figures and the Matplotlib
cache after the checks, including on failure.
