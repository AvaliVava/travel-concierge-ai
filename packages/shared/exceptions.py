"""Sanitized failures that may cross application construction boundaries."""


class ConfigurationError(ValueError):
    """Configuration failed validation without exposing its values."""
