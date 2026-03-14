from __future__ import annotations

import pandas as pd

from src.config import Settings
from src.db.postgres import fetch_dataframe


def extract_relational_sources(settings: Settings) -> tuple[pd.DataFrame, pd.DataFrame]:
    pais_envejecimiento = fetch_dataframe(
        settings,
        settings.src_db_name,
        "SELECT * FROM public.pais_envejecimiento ORDER BY id_pais",
    )
    pais_poblacion = fetch_dataframe(
        settings,
        settings.src_db_name,
        "SELECT * FROM public.pais_poblacion ORDER BY pais",
    )
    return pais_envejecimiento, pais_poblacion
