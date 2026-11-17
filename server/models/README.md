# Defect model directory

Place an optional secondary defect-detection checkpoint here.

Recommended demo checkpoint:

- `insulator_defect_rtdetr_r18.pt`

The service will use it if `DEFECT_MODEL_PATH` points to an existing `.pt` file.
If the file is missing, the pipeline will use a conservative image-anomaly fallback
and mark uncertain boxes as `suspected_defect`, without pretending to be a mature model.

