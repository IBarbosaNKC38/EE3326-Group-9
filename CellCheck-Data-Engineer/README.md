# CellCheck — Group 9 Data Engineer handoff

Local, review-only implementation based on main commit 5cef51b. No GitHub changes have been made. The included notebook changes only Parts A (proposed soh_percent helper) and D. Other roles' placeholders are intentionally left intact.

## Run from this folder

Python, NumPy and Pandas were verified using NumPy 2.3.5 and Pandas 3.0.1. Install the dependencies in a normal Python environment:

```powershell
python -m pip install -r requirements.txt
python generate_data.py
$env:PYTHONPATH = "src"
python verify_part_d.py
python -m pytest -v
python create_reports.py
```

On Linux/macOS use `PYTHONPATH=src python create_reports.py` and the analogous command for the verifier. Alternatively, the tests can be run without pytest using `python -m unittest discover -s tests -v` after setting PYTHONPATH.

Verified locally: all seven original Part D checks passed (7/7); all four authored unittest cases passed. Pytest, Matplotlib and Jupyter were not available in the local Python runtime, so pytest and full notebook execution were not performed. SVG plots were generated directly from cleaned data. The standalone verifier uses the original Part D checks; the notebook remains incomplete in other parts.

## Results for the presentation

- Raw dataset: 5,134 observations, nine cells; 5,109 unique observations after removal of 25 exact duplicates.
- 40 missing capacities, eight nonpositive capacities, 15 rolling-median capacity spikes and 20 missing/invalid resistance values among deduplicated rows.
- After cleanup, no capacity or resistance values remain missing.
- C03 is End-of-Life at 76.30% SOH. C04–C06 are Healthy; five other cells are Degraded.
- LFP mean SOH is 98.66%, NMC 84.20%, NCA 83.12%. C06 has only 300 cycles, so comparisons at the latest cycle are not equal-age comparisons.
- SOH above 100% can occur because synthetic initial capacity varies around nominal; do not clip it.
- See reports/ for data tables and two presentation-ready plots. Curves describe this synthetic dataset, not a validated real-world battery model.

## Suggested 60–90 second presentation notes

Explain that the dataset contains nine lithium-ion cells across NMC, LFP and NCA chemistries, with one shorter history. Show the 5,134-to-5,109 row count reduction. Explain how the pipeline makes a copy, removes exact duplicates, converts values to numeric, masks invalid zero capacities, sorts by cell and cycle, detects spikes exceeding five percent of an 11-point centered rolling median, and fills missing values within each cell so values never leak from one cell to another. Show the SOH plot and chemistry table. C03 falls below 80%, while LFP is healthiest in the synthetic observations. Point out the shorter C06 history and explain that the seven instructor checks passed. Finally, mention that interpolation is intended for offline analysis and would use future measurements if used online.

## Integration checklist

- Confirm the team has not assigned soh_percent to another member. Merge the helper into the existing basics.py rather than replacing other authors' functions.
- Merge data_pipeline.py into src/cellcheck, preserving the package's other modules and existing dependency configuration.
- Merge the notebook's Part D implementation and agreed helper rather than overwrite teammates' work. The notebook is under notebooks/ per the instructor's required layout.
- The latest_status function uses the rubric's classification thresholds directly so Part D can run independently of the unfinished Part B code.
- If the team chooses to centralize classification, replace the vectorized classification with the team's health_status while keeping the same boundaries.
- Add your actual name above your authored tests only after reviewing and understanding them. Follow course AI-assistance and attribution rules; commit genuine contributions via your own account.
- The full team still needs to integrate Parts A–F, test the merged package, complete documentation and record the video. No commits, releases, milestone submissions or extra-credit claims have been made.
