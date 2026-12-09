from app.main import health


def test_health_function_returns_ok() -> None:
    """The public health function returns the baseline response."""
    assert health() == {"status": "ok"}
