"""Data loading and splitting utilities for the airfoil self-noise project."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "airfoil_self_noise.dat"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

COLUMNS = [
    "frequency",
    "angle_of_attack",
    "chord_length",
    "free_stream_velocity",
    "suction_side_thickness",
    "sound_pressure_level",
]

FEATURES = COLUMNS[:-1]
TARGET = "sound_pressure_level"

# Physical configuration = same airfoil/setup, different frequency measurements.
CONFIG_COLUMNS = [
    "angle_of_attack",
    "chord_length",
    "free_stream_velocity",
    "suction_side_thickness",
]


def load_raw_data(path: str | Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load the raw UCI airfoil self-noise dataset."""
    return pd.read_csv(path, sep=r"\s+", header=None, names=COLUMNS)


def add_config_id(df: pd.DataFrame) -> pd.DataFrame:
    """Add a stable configuration ID for group-aware splitting."""
    df = df.copy()
    config_keys = df[CONFIG_COLUMNS].astype(str).agg("|".join, axis=1)
    codes, uniques = pd.factorize(config_keys, sort=True)
    df["config_id"] = codes
    return df


def split_data(
    df: pd.DataFrame,
    train_size: float = 0.70,
    val_size: float = 0.15,
    test_size: float = 0.15,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split by physical configuration to avoid leakage across partitions.

    Rows that share the same (angle, chord, velocity, thickness) configuration
    are kept in the same partition. This tests generalisation to unseen
    experimental setups, not just unseen frequency points from known setups.
    """
    if not np.isclose(train_size + val_size + test_size, 1.0):
        raise ValueError("Split sizes must sum to 1.0")

    df = add_config_id(df)
    rng = np.random.default_rng(random_state)
    config_ids = df["config_id"].unique()
    rng.shuffle(config_ids)

    n = len(config_ids)
    n_train = int(round(n * train_size))
    n_val = int(round(n * val_size))
    # Ensure every partition gets at least one config and all configs are used.
    n_train = max(1, min(n_train, n - 2))
    n_val = max(1, min(n_val, n - n_train - 1))
    n_test = n - n_train - n_val
    if n_test < 1:
        raise ValueError("Split leaves no configurations for the test set")

    train_ids = set(config_ids[:n_train])
    val_ids = set(config_ids[n_train : n_train + n_val])
    test_ids = set(config_ids[n_train + n_val :])

    train = df[df["config_id"].isin(train_ids)].copy()
    val = df[df["config_id"].isin(val_ids)].copy()
    test = df[df["config_id"].isin(test_ids)].copy()

    # Sanity checks: no config leakage.
    assert train_ids.isdisjoint(val_ids)
    assert train_ids.isdisjoint(test_ids)
    assert val_ids.isdisjoint(test_ids)
    assert len(train) + len(val) + len(test) == len(df)

    return train, val, test


def save_splits(
    train: pd.DataFrame,
    val: pd.DataFrame,
    test: pd.DataFrame,
    directory: str | Path = PROCESSED_DATA_DIR,
) -> None:
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    train.to_csv(directory / "train.csv", index=False)
    val.to_csv(directory / "val.csv", index=False)
    test.to_csv(directory / "test.csv", index=False)


def load_split(
    name: str,
    directory: str | Path = PROCESSED_DATA_DIR,
) -> pd.DataFrame:
    path = Path(directory) / f"{name}.csv"
    return pd.read_csv(path)


def get_xy(df: pd.DataFrame, features: list[str] | None = None, target: str = TARGET):
    """Return feature matrix X and target vector y as numpy arrays."""
    features = FEATURES if features is None else features
    X = df[features].to_numpy(dtype=np.float32)
    y = df[target].to_numpy(dtype=np.float32)
    return X, y
