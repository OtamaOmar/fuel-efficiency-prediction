from __future__ import annotations

from pathlib import Path
import argparse
import re
from typing import Optional

import pandas as pd


def normalize_name(name: str) -> str:
    """Normalize a column name for flexible matching."""
    return re.sub(r"[^a-z0-9]", "", str(name).strip().lower())


def find_column(df: pd.DataFrame, candidates: list[str]) -> Optional[str]:
    """Find the first matching column using normalized names."""
    normalized_to_original = {normalize_name(c): c for c in df.columns}
    for candidate in candidates:
        normalized_candidate = normalize_name(candidate)
        if normalized_candidate in normalized_to_original:
            return normalized_to_original[normalized_candidate]
    return None


def extract_year_from_name(file_stem: str, sheet_name: str) -> Optional[int]:
    """Extract a 4-digit year from file name, then sheet name."""
    for text in (file_stem, sheet_name):
        matches = re.findall(r"(19\d{2}|20\d{2}|21\d{2})", text)
        if matches:
            return int(matches[0])
    return None


def merge_excel_files(
    input_dir: Path,
    output_file: Path,
    excluded_names: Optional[set[str]] = None,
) -> pd.DataFrame:
    """Merge all Excel sheets from all Excel files in input_dir."""
    excluded_lower = {output_file.name.lower()}
    if excluded_names:
        excluded_lower.update(name.lower() for name in excluded_names)

    excel_files = sorted(
        [
            p
            for p in input_dir.iterdir()
            if p.is_file()
            and p.suffix.lower() in {".xlsx", ".xls", ".xlsm"}
            and p.name.lower() not in excluded_lower
            and not p.name.startswith("~$")
        ]
    )

    if not excel_files:
        raise FileNotFoundError(f"No Excel files found in: {input_dir}")

    merged_frames: list[pd.DataFrame] = []

    distance_candidates = ["distance", "totaldistance", "tripdistance", "distancemi", "miles"]
    fuel_candidates = [
        "fuelused",
        "fuel",
        "totalfuel",
        "fuelconsumed",
        "gallonsused",
        "litersused",
    ]

    for excel_path in excel_files:
        all_sheets = pd.read_excel(excel_path, sheet_name=None)

        for sheet_name, df in all_sheets.items():
            if df.empty:
                continue

            current = df.copy()
            year_from_name = extract_year_from_name(excel_path.stem, str(sheet_name))

            model_year_col = find_column(current, ["modelyear", "year"])
            if model_year_col is not None:
                year_values = pd.to_numeric(current[model_year_col], errors="coerce")
            else:
                year_values = year_from_name

            distance_col = find_column(current, distance_candidates)
            fuel_col = find_column(current, fuel_candidates)

            if distance_col is not None and fuel_col is not None:
                distance_values = pd.to_numeric(current[distance_col], errors="coerce")
                fuel_values = pd.to_numeric(current[fuel_col], errors="coerce")
                fuel_values = fuel_values.where(fuel_values != 0)
                fuel_efficiency_values = distance_values / fuel_values
            else:
                rnd_adj_fe_col = find_column(
                    current,
                    ["rnd_adj_fe", "rndadjfe", "fueleconomy", "fuel_efficiency", "fuelefficiency"],
                )
                if rnd_adj_fe_col is not None:
                    fuel_efficiency_values = pd.to_numeric(current[rnd_adj_fe_col], errors="coerce")
                else:
                    fe_bag_cols = [
                        col
                        for col in current.columns
                        if normalize_name(col) in {"febag1", "febag2", "febag3", "febag4"}
                    ]
                    if fe_bag_cols:
                        fuel_efficiency_values = (
                            current[fe_bag_cols].apply(pd.to_numeric, errors="coerce").mean(axis=1)
                        )
                    else:
                        raise ValueError(
                            f"Could not compute fuel_efficiency for file '{excel_path.name}', sheet '{sheet_name}'. "
                            "Expected either (distance and fuel_used) columns or a precomputed fuel economy column (e.g., RND_ADJ_FE)."
                        )

            current["year"] = year_values
            current["fuel_efficiency"] = fuel_efficiency_values

            ordered_columns = ["year", "fuel_efficiency"] + [
                col for col in current.columns if col not in {"year", "fuel_efficiency"}
            ]
            current = current[ordered_columns]
            merged_frames.append(current)

    if not merged_frames:
        raise ValueError("No non-empty sheets found in the Excel files.")

    merged_df = pd.concat(merged_frames, ignore_index=True)

    before_rows = len(merged_df)
    merged_df = merged_df.drop_duplicates(ignore_index=True)
    removed_rows = before_rows - len(merged_df)
    print(f"Removed {removed_rows} duplicate rows from merged data.")

    if "year" in merged_df.columns:
        merged_df = merged_df.sort_values(by="year", na_position="last", ignore_index=True)

    output_file.parent.mkdir(parents=True, exist_ok=True)
    merged_df.to_excel(output_file, index=False)
    return merged_df


def build_final_dataframe(merged_df: pd.DataFrame) -> pd.DataFrame:
    """Create a cleaned final dataset with project-focused columns."""
    final_df = pd.DataFrame(index=merged_df.index)

    def pick_series(candidates: list[str]) -> pd.Series:
        col = find_column(merged_df, candidates)
        if col is None:
            return pd.Series([pd.NA] * len(merged_df), index=merged_df.index)
        return merged_df[col]

    final_df["car_id"] = pick_series(["test vehicle id", "testvehicleid", "car_id", "vehicle_id"])
    final_df["car_make"] = pick_series(["represented test veh make", "representedtestvehmake", "car_make", "make"])
    final_df["car_model"] = pick_series(
        ["represented test veh model", "representedtestvehmodel", "car_model", "model"]
    )

    year_series = pick_series(["year", "model year", "modelyear"])
    final_df["year"] = pd.to_numeric(year_series, errors="coerce")

    distance_col = find_column(
        merged_df,
        ["distance", "totaldistance", "tripdistance", "distance_mi", "distancemi", "distance_km", "distancekm", "miles", "km"],
    )
    fuel_col = find_column(
        merged_df,
        ["fuel_used", "fuelused", "fuel", "totalfuel", "fuelconsumed", "gallonsused", "litersused", "fuel_liters", "fuel_gallons"],
    )

    if distance_col is not None:
        final_df["distance"] = pd.to_numeric(merged_df[distance_col], errors="coerce")
    if fuel_col is not None:
        final_df["fuel_used"] = pd.to_numeric(merged_df[fuel_col], errors="coerce")

    if "distance" in final_df.columns and "fuel_used" in final_df.columns:
        denom = final_df["fuel_used"].where(final_df["fuel_used"] != 0)
        final_df["fuel_efficiency"] = final_df["distance"] / denom
    else:
        eff_series = pick_series(["fuel_efficiency", "rnd_adj_fe", "rndadjfe", "fueleconomy"])
        final_df["fuel_efficiency"] = pd.to_numeric(eff_series, errors="coerce")

    final_df["fuel_type"] = pick_series(["test fuel type description", "testfueltypedescription", "fuel_type", "fueltype"])
    final_df["engine_size_l"] = pd.to_numeric(
        pick_series(["test veh displacement (l)", "testvehdisplacementl", "engine_size", "enginesizel"]),
        errors="coerce",
    )
    final_df["driving_cycle"] = pick_series(
        ["test procedure description", "testproceduredescription", "driving_cycle", "drivingcycle"]
    )
    final_df["fe_unit"] = pick_series(["fe_unit", "feunit"])

    make_clean = final_df["car_make"].fillna("").astype(str).str.strip()
    model_clean = final_df["car_model"].fillna("").astype(str).str.strip()
    car_name = (make_clean + " " + model_clean).str.strip()
    final_df["car_name"] = car_name.where(car_name != "", pd.NA)

    ordered = ["car_id", "car_make", "car_model", "car_name", "year"]
    if "distance" in final_df.columns:
        ordered.append("distance")
    if "fuel_used" in final_df.columns:
        ordered.append("fuel_used")
    ordered.extend(["fuel_efficiency", "fuel_type", "engine_size_l", "driving_cycle", "fe_unit"])
    final_df = final_df[ordered]

    # Keep core columns even if sparse; drop only optional columns that are entirely empty.
    core_cols = {"car_id", "car_make", "car_model", "car_name", "year", "fuel_efficiency"}
    drop_cols = [c for c in final_df.columns if c not in core_cols and final_df[c].isna().all()]
    final_df = final_df.drop(columns=drop_cols)

    return final_df


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Merge Excel files/sheets, add year and fuel_efficiency, then create final.xlsx."
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=Path("."),
        help="Folder that contains Excel files (default: current folder).",
    )
    parser.add_argument(
        "--output-file",
        type=Path,
        default=Path("merged_output.xlsx"),
        help="Output merged Excel file (default: merged_output.xlsx).",
    )
    parser.add_argument(
        "--final-file",
        type=Path,
        default=Path("final.xlsx"),
        help="Output cleaned final Excel file (default: final.xlsx).",
    )

    args = parser.parse_args()

    merged_path = args.output_file.resolve()
    final_path = args.final_file.resolve()

    merged_df = merge_excel_files(
        args.input_dir.resolve(),
        merged_path,
        excluded_names={args.final_file.name},
    )
    final_df = build_final_dataframe(merged_df)

    final_path.parent.mkdir(parents=True, exist_ok=True)
    final_df.to_excel(final_path, index=False)

    print(f"Merged file created: {merged_path}")
    print(f"Final cleaned file created: {final_path}")


if __name__ == "__main__":
    main()
