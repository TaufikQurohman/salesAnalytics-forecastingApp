from pathlib import Path
from typing import BinaryIO

import pandas as pd


DEFAULT_DATASET_PATH = Path("dataset") / "train.csv"
SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls"}


def load_default_data(path: Path = DEFAULT_DATASET_PATH) -> pd.DataFrame:
    """Load the default dataset from the local dataset folder."""
    if not path.exists():
        raise FileNotFoundError(f"Dataset default tidak ditemukan: {path}")

    return pd.read_csv(path)


def load_uploaded_file(uploaded_file: BinaryIO) -> pd.DataFrame:
    """Load a CSV/XLSX file uploaded from Streamlit."""
    if uploaded_file is None:
        raise ValueError("File upload kosong.")

    file_name = getattr(uploaded_file, "name", "")
    extension = Path(file_name).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(f"Format file tidak didukung. Gunakan: {supported}")

    if extension == ".csv":
        return pd.read_csv(uploaded_file)

    return pd.read_excel(uploaded_file, engine="openpyxl")


def get_column_options(df: pd.DataFrame) -> list[str]:
    """Return dataframe columns as a clean list for UI controls."""
    return [str(column) for column in df.columns]
