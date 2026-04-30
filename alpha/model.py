import numpy as np
import pandas as pd

from alpha.config import CONTEXT_LEN, HORIZON, MODEL_REPO

_model_singleton = None


def load_model():
    """Load TimesFM 2.x model (lazy singleton — downloads weights on first call)."""
    global _model_singleton
    if _model_singleton is not None:
        return _model_singleton

    import timesfm
    from timesfm.timesfm_2p5.timesfm_2p5_torch import TimesFM_2p5_200M_torch

    model = TimesFM_2p5_200M_torch.from_pretrained(MODEL_REPO)
    model.compile(timesfm.ForecastConfig(
        max_context=CONTEXT_LEN,
        max_horizon=HORIZON,
    ))
    _model_singleton = model
    return model


def predict_next_close(prices: pd.Series, model) -> float:
    """Predict the next closing price using TimesFM.

    Applies log-transform on input and exponentiates the output.
    Uses the last CONTEXT_LEN data points.
    """
    series = prices.iloc[-CONTEXT_LEN:].values.astype(float)
    log_series = np.log(series)

    point_forecast, _ = model.forecast(
        horizon=HORIZON,
        inputs=[log_series],
    )
    return float(np.exp(point_forecast[0][0]))
