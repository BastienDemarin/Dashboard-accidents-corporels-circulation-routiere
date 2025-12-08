import polars as pl
from typing import Dict

def map_column_with_join(df: pl.DataFrame, col: str, mapping: Dict, 
                         new_col: str, default: str = "Inconnu") -> pl.DataFrame:
    """Mappe une colonne en utilisant une jointure."""
    map_df = pl.DataFrame({
        col: list(mapping.keys()), 
        new_col: list(mapping.values())
    })
    return (
        df.join(map_df, on=col, how="left")
        .with_columns(pl.col(new_col).fill_null(default))
    )