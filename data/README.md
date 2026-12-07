# Data

The data files are not committed to this repository. Download them from the official source.

**Source:** US EPA, "Data on Cars used for Testing Fuel Economy"
https://www.epa.gov/compliance-and-fuel-economy-data/data-cars-used-testing-fuel-economy

The project uses six annual Excel files (model years 2020, 2022, 2023, 2024, 2025 and 2026). Place them in this folder with these names, which the code expects:

| Model year | File name |
|---|---|
| 2020 | 20tstcar-2021-03-02.xlsx |
| 2022 | 22-testcar-2023-06-13.xlsx |
| 2023 | 23-testcar-2024-05-17_0.xlsx |
| 2024 | 24-testcar-2025-05.xlsx |
| 2025 | 25-testcar-2026-01-21.xlsx |
| 2026 | 26-testcar-2026-01-21.xlsx |

EPA republishes these files with new dates. When this README was written, the EPA page listed the 2026 file as `26-testcar-2026-11-24.xlsx`, not the 2026-01-21 version used in the project. If you download a newer file, rename it to the name above (or update the file list in the code). Results may then differ slightly from those in the main README. The 2021 file was not used.

Running the notebook also writes `testcar_merged.xlsx` into this folder. It is ignored by git.
