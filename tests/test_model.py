import numpy as np
import pandas as pd
import pytest


def test_predict_next_close_returns_positive_float():
    """Test predict_next_close with a mocked model."""
    from unittest.mock import MagicMock

    from alpha.model import predict_next_close

    mock_model = MagicMock()
    # TimesFM returns (point_forecast, quantile_forecast); point_forecast shape (batch, horizon)
    mock_model.forecast.return_value = (np.array([[np.log(195.0)]]), None)

    prices = pd.Series(150.0 + np.cumsum(np.random.randn(600) * 0.3))
    result = predict_next_close(prices, mock_model)

    assert isinstance(result, float)
    assert result > 0
    assert result == pytest.approx(195.0, rel=1e-5)


def test_predict_next_close_uses_log_transform():
    """Verify model.forecast receives log-transformed data."""
    from unittest.mock import MagicMock, call

    import alpha.config as config
    from alpha.model import predict_next_close

    mock_model = MagicMock()
    mock_model.forecast.return_value = (np.array([[np.log(200.0)]]), None)

    n = config.CONTEXT_LEN + 50
    prices = pd.Series(np.ones(n) * 100.0)
    predict_next_close(prices, mock_model)

    call_args = mock_model.forecast.call_args
    inputs = call_args.kwargs["inputs"] if "inputs" in call_args.kwargs else call_args.args[0]
    input_series = inputs[0]
    assert np.allclose(input_series, np.log(100.0))


def test_predict_uses_last_context_len_rows():
    """Verify only last CONTEXT_LEN rows are used."""
    from unittest.mock import MagicMock

    import alpha.config as config
    from alpha.model import predict_next_close

    mock_model = MagicMock()
    mock_model.forecast.return_value = (np.array([[np.log(150.0)]]), None)

    prices = pd.Series(np.linspace(100, 200, config.CONTEXT_LEN + 200))
    predict_next_close(prices, mock_model)

    call_args = mock_model.forecast.call_args
    inputs = call_args.kwargs["inputs"] if "inputs" in call_args.kwargs else call_args.args[0]
    assert len(inputs[0]) == config.CONTEXT_LEN
