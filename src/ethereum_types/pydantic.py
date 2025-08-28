"""
Pydantic compatibility layer for ethereum-types.

This module provides Pydantic v2 integration. The functions here will only
be called by Pydantic itself when ethereum-types are used in Pydantic models.
If Pydantic is not installed, these functions are never called.
"""

from typing import Any, Type


def make_pydantic_schema_for_type(eth_type: Type[Any]) -> Any:
    """
    Create a Pydantic core schema for an ethereum type that auto-converts
    from int/bytes to the appropriate type.

    This function is only called by Pydantic when it's installed and being
    used.
    """
    from pydantic_core import core_schema  # type: ignore[import-not-found]

    def validator(value: Any, _info: Any) -> Any:
        if isinstance(value, eth_type):
            return value
        try:
            return eth_type(value)
        except (OverflowError, ValueError) as e:
            raise ValueError(
                f"Cannot convert {value} to {eth_type.__name__}: {e}"
            )

    def serializer(value: Any) -> int:
        return int(value)

    return core_schema.with_info_before_validator_function(
        validator,
        core_schema.any_schema(),
        serialization=core_schema.plain_serializer_function_ser_schema(
            serializer,
            return_schema=core_schema.int_schema(),
            when_used="json",
        ),
    )


try:
    from pydantic import (  # type: ignore[import-not-found]
        BaseModel,
        ConfigDict,
    )

    class FrozenBaseModel(BaseModel):  # type: ignore[no-any-unimported]
        """
        A pydantic BaseModel that is frozen (immutable), similar to
        @slotted_freezable for dataclasses.

        This provides:
        - Immutability via frozen=True
        - No extra fields allowed via extra="forbid"
        - Arbitrary types allowed for ethereum-types integration

        Note: Unlike @slotted_freezable for dataclasses, this doesn't provide
        true memory efficiency via __slots__ as Pydantic v2 requires __dict__
        for its internal machinery.
        """

        model_config = ConfigDict(
            frozen=True, extra="forbid", arbitrary_types_allowed=True
        )

except ImportError:
    # If pydantic is not installed, create a placeholder that raises an error
    class FrozenBaseModel:  # type: ignore[no-redef]
        """Placeholder for when pydantic is not installed."""

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            raise ImportError(
                "FrozenBaseModel requires pydantic. "
                "Install with: pip install ethereum-types[pydantic]"
            )
