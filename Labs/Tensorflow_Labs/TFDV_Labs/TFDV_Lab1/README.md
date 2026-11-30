# TFDV Lab 1: Validating the Census Income Data

This lab uses [TensorFlow Data Validation (TFDV)](https://www.tensorflow.org/tfx/data_validation/get_started) on the Census Income dataset to compute statistics, infer a schema, find anomalies in new data, and look at slices of the data. Everything is in [TFDV_Lab1.ipynb](TFDV_Lab1.ipynb). My own work is in the **"My Additions"** section near the end.

## How to Run

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook TFDV_Lab1.ipynb      # then Run All
```

Tested with Python 3.11, TFDV 1.21.0 and pandas 2.3.3 on macOS (Apple Silicon).

## My Changes

### Bug fixes
- **`util.add_extra_rows()` crashed on pandas 2** because `DataFrame.append` was removed. The bad rows were never added, so both anomaly checks said "No anomalies found." I switched to `pd.concat`. Now the notebook finds the 3 anomalies the lab text describes.
- **The pandas row index ended up in the schema** as a fake feature (`__index_level_0__`). Fixed with `reset_index(drop=True)` after splitting and filtering, and `to_csv(..., index=False)` for the slice CSV.
- **Slices were picked by position** (`datasets[4]` and so on). I added `get_slice_stats()` to `util.py` to look them up by name.

### Additions
1. **Stricter schema + my own bad rows.** I added ranges for `hours-per-week`, `capital-gain` and `capital-loss`, and wrote `add_my_extra_rows()` with 4 new bad rows. TFDV catches all 4.
2. **Serving environment.** Serving data has no `label`, so I used `TRAINING` / `SERVING` environments to stop TFDV reporting it as missing.
3. **Skew detection.** I made a shifted serving set (older and more self-employed people). TFDV flags `workclass` but not `age`.
4. **Income slices.** I compared the `<=50K` and `>50K` groups.

## Proofs

| File | Shows |
|---|---|
| [01_baseline_original_notebook.txt](proofs/01_baseline_original_notebook.txt) | Original notebook: the `append` crash and "No anomalies found" |
| [02_fixed_notebook_outputs.txt](proofs/02_fixed_notebook_outputs.txt) | Fixed notebook runs with 0 errors, plus the output of each addition |
| [03_facets_eval_vs_train.png](proofs/03_facets_eval_vs_train.png) | Eval vs train statistics, showing the bad `age` values (0 and 1000) |
| [04_anomalies_my_rows.png](proofs/04_anomalies_my_rows.png) | My 4 bad rows caught by the stricter schema |
| [05_skew_detection.png](proofs/05_skew_detection.png) | Skew detected on `workclass` |

## Reflection

The main thing I learned is that a notebook can run to the end and still be broken. After the pandas error, the lab kept going and said "No anomalies found". That looked like good news, but it really meant the bad data was never added. I now check that a check can actually fail, not just that it passes.

I also learned the inferred schema is only a starting point. It knew the types and categories, but it accepted 168 hours a week and a negative capital gain until I added ranges myself. TFDV also checks each column on its own: a row with "Masters" and `education-num = 8` got through, because both values are fine separately, even though Masters is 14 everywhere else.

The skew part was the most interesting. When I shifted the serving data, no single value was wrong, but the overall mix changed, and TFDV caught that for `workclass`. It missed the `age` shift, though: the mean went up 7 years, but the divergence (0.046) was just under my threshold (0.05). So choosing thresholds matters. Too high and you miss real changes, too low and you get false alarms.

If I kept working on this, I would lower the threshold for numeric features, and save the schema to a file so it can be used as a check in a pipeline that stops when new data has anomalies.
