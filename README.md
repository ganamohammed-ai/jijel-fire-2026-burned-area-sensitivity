# Jijel burned-area sensitivity and reference evaluation

Analysis code supporting **Sensitivity and reference evaluation of burned area mapping after the August 2026 Jijel fires in Algeria**, by Mohamed Gana and Chaima Touaba. Release 1.0.0 matches manuscript v20.

## Reproduce the portable checks

Download and extract the companion Zenodo data archive. Install Python 3.12 or later, numpy and rasterio. From the extracted data root, run:

```sh
python /path/to/this/repository/code/reproduce_reference_point_estimates.py --package .
python /path/to/this/repository/code/principal_modis_comparison.py --package .
```

The first check reproduces reference area, stratified accuracy and weighted AUC from 286 supplied sites (251 classified). The second reproduces the QA-screened principal-composite/MODIS comparison. These scripts write refreshed output tables under `analysis/`.

## Scope and limitations

The portable checks do not regenerate reference labels, authenticate field visits or rerun all raw satellite processing. `code/source_workflows/` preserves original analysis scripts; these require the full original input tree and local path configuration. Its environment file documents the source analysis environment. No authentication keys, raw satellite stacks or validation images are included.

The campaign was confirmed as 22–24 October and 11–14 November 2026. No individual site-date assignment is inferred. Legacy dates are retained separately in the data archive. Ordinal reference categories are not continuous CBI measurements.

Author-owned code: MIT. Companion author-owned data: CC BY 4.0. Third-party products retain their provider terms.

## Public identifiers

Companion data: https://doi.org/10.5281/zenodo.24612746

Code repository: https://github.com/ganamohammed-ai/jijel-fire-2026-burned-area-sensitivity

The root-level portable scripts are identical to `code/` inside `Jijel_Fire_v20_Code_English.zip`. For the standalone root scripts, omit `code/` from the commands above. The ZIP preserves the complete source directory structure, including archived source workflows.
