"""
Tests for pydantic integration with frozen classes.
Mirrors all tests from test_frozen.py but for pydantic models.
"""

import pytest

# Skip entire module if pydantic is not installed
pytest.importorskip("pydantic")

from pydantic import (  # type: ignore[import-not-found] # noqa: E402
    ValidationError,
)

from ethereum_types.pydantic import FrozenBaseModel  # noqa: E402


class MockPydantic(FrozenBaseModel):
    a: int
    b: str


def test_slotted_freezable_init_signature() -> None:
    """Pydantic models have different signature handling, but fields should be present."""
    assert "a" in MockPydantic.model_fields
    assert "b" in MockPydantic.model_fields
    assert MockPydantic.model_fields["a"].annotation == int
    assert MockPydantic.model_fields["b"].annotation == str


def test_slotted_freezable_init() -> None:
    """Test initialization with keyword arguments (pydantic style)."""
    keyword = MockPydantic(b="2", a=1)
    assert keyword.a == 1
    assert keyword.b == "2"

    another = MockPydantic(a=1, b="2")
    assert another.a == 1
    assert another.b == "2"


def test_slotted_freezable_frozen() -> None:
    """Test that pydantic models are frozen."""
    value = MockPydantic(a=1, b="2")
    with pytest.raises(ValidationError) as exc_info:
        value.a = 2
    assert "frozen_instance" in str(exc_info.value)

    with pytest.raises(ValidationError) as exc_info:
        value.b = "3"
    assert "frozen_instance" in str(exc_info.value)
    with pytest.raises(ValidationError) as exc_info:
        del value.a
    assert "frozen_instance" in str(exc_info.value)


def test_slotted_freezable_init_thawed_frozen() -> None:
    """
    Pydantic doesn't support the _frozen parameter like dataclasses do.
    The frozen state is a class-level config in pydantic, not instance-level.
    This test verifies that our FrozenSlottedBaseModel is properly frozen.
    """
    assert MockPydantic.model_config.get("frozen") is True
    value = MockPydantic(a=1, b="2")
    with pytest.raises(ValidationError):
        value.a = 2


def test_slotted_freezable_modify() -> None:
    """Test model_copy works as the pydantic equivalent of modify."""
    before = MockPydantic(a=1, b="2")
    after = before.model_copy(update={"a": 3})

    assert before.a == 1
    assert after.a == 3
    assert before.b == after.b
    assert after is not before
