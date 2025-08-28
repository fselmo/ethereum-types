"""
Tests for pydantic integration with ethereum numeric types.
"""

import json

import pytest

from ethereum_types.numeric import U8, U32, U64, U256, Uint

# Skip entire module if pydantic is not installed
pytest.importorskip("pydantic")

from pydantic import (  # type: ignore[import-not-found] # noqa: E402
    BaseModel,
    ValidationError,
)


def test_numeric_types_in_pydantic_models() -> None:
    """Test that ethereum numeric types work in pydantic models."""

    class Model(BaseModel):  # type: ignore[no-any-unimported]
        u8_val: U8
        u32_val: U32
        u64_val: U64
        u256_val: U256
        uint_val: Uint

    m = Model(
        u8_val=100,
        u32_val=1000,
        u64_val=10000,
        u256_val=100000,
        uint_val=1000000,
    )

    assert isinstance(m.u8_val, U8)
    assert isinstance(m.u32_val, U32)
    assert isinstance(m.u64_val, U64)
    assert isinstance(m.u256_val, U256)
    assert isinstance(m.uint_val, Uint)

    assert int(m.u8_val) == 100
    assert int(m.u32_val) == 1000
    assert int(m.u64_val) == 10000
    assert int(m.u256_val) == 100000
    assert int(m.uint_val) == 1000000


def test_numeric_overflow_validation() -> None:
    """Test that overflow is caught during pydantic validation."""

    class Model(BaseModel):  # type: ignore[no-any-unimported]
        value: U8

    # Valid value
    m = Model(value=255)
    assert int(m.value) == 255

    # Overflow should raise ValidationError
    with pytest.raises(ValidationError) as exc_info:
        Model(value=256)
    assert "Cannot convert 256 to U8" in str(exc_info.value)

    # Negative should also fail
    with pytest.raises(ValidationError) as exc_info:
        Model(value=-1)
    assert "Cannot convert -1 to U8" in str(exc_info.value)


def test_numeric_json_serialization() -> None:
    """Test JSON serialization of numeric types in pydantic models."""

    class Model(BaseModel):  # type: ignore[no-any-unimported]
        small: U8
        medium: U32
        large: U256

    m = Model(small=10, medium=1000, large=2**200)

    as_dict = m.model_dump()
    assert as_dict == {"small": 10, "medium": 1000, "large": 2**200}

    as_json_dict = json.loads(m.model_dump_json())
    assert as_json_dict["small"] == 10
    assert as_json_dict["medium"] == 1000
    assert as_json_dict["large"] == 2**200


def test_numeric_string_conversion() -> None:
    """Test that numeric strings are converted to ethereum types."""

    class Model(BaseModel):  # type: ignore[no-any-unimported]
        value: U64

    m = Model(value="12345")
    assert isinstance(m.value, U64)
    assert int(m.value) == 12345

    with pytest.raises(ValidationError):
        Model(value="0xff")

    with pytest.raises(ValidationError):
        Model(value="not a number")


def test_numeric_operations_in_pydantic() -> None:
    """Test that numeric operations work on values from pydantic models."""

    class Account(BaseModel):  # type: ignore[no-any-unimported]
        balance: U256
        nonce: U64

    acc = Account(balance=1000, nonce=5)

    new_balance = acc.balance + U256(500)
    assert new_balance == U256(1500)
    assert isinstance(new_balance, U256)

    with pytest.raises(TypeError):
        acc.balance + 500  # type: ignore[operator]  # Should not work with plain int

    with pytest.raises(OverflowError):
        acc.balance - U256(2000)  # Would underflow

    doubled = acc.balance * U256(2)
    assert doubled == U256(2000)

    halved = acc.balance // U256(2)
    assert halved == U256(500)

    remainder = acc.balance % U256(300)
    assert remainder == U256(100)

    squared = acc.nonce ** U64(2)
    assert squared == U64(25)

    assert acc.balance > U256(500)
    assert acc.balance >= U256(1000)
    assert acc.balance == U256(1000)
    assert acc.balance <= U256(1000)
    assert acc.balance < U256(2000)
    assert acc.nonce != U64(10)

    assert acc.nonce & U64(1) == U64(1)
    assert acc.nonce | U64(2) == U64(7)
    assert acc.nonce ^ U64(3) == U64(6)
    assert acc.nonce << U64(1) == U64(10)
    assert acc.nonce >> U64(1) == U64(2)

    big = U8(250)
    wrapped = big.wrapping_add(U8(10))
    assert wrapped == U8(4)

    assert acc.balance.to_be_bytes() == b"\x03\xe8"
    assert acc.balance.to_be_bytes32().startswith(b"\x00\x00\x00")
    assert acc.nonce.bit_length() == Uint(3)


def test_all_numeric_types_overflow() -> None:
    """Test overflow validation for all fixed numeric types."""

    class AllTypes(BaseModel):  # type: ignore[no-any-unimported]
        u8: U8
        u32: U32
        u64: U64
        u256: U256

    m = AllTypes(u8=255, u32=2**32 - 1, u64=2**64 - 1, u256=2**256 - 1)
    assert int(m.u8) == 255
    assert int(m.u32) == 2**32 - 1
    assert int(m.u64) == 2**64 - 1
    assert int(m.u256) == 2**256 - 1

    with pytest.raises(ValidationError):
        AllTypes(u8=256, u32=0, u64=0, u256=0)

    with pytest.raises(ValidationError):
        AllTypes(u8=0, u32=2**32, u64=0, u256=0)

    with pytest.raises(ValidationError):
        AllTypes(u8=0, u32=0, u64=2**64, u256=0)

    with pytest.raises(ValidationError):
        AllTypes(u8=0, u32=0, u64=0, u256=2**256)


def test_model_copy_with_numeric_types() -> None:
    """Test that model_copy works correctly with numeric types."""

    class State(BaseModel):  # type: ignore[no-any-unimported]
        counter: U64
        total: U256

    s1 = State(counter=10, total=1000)

    s2 = s1.model_copy(update={"counter": 20})
    assert s1.counter == U64(10)
    assert s2.counter == U64(20)
    assert s2.total == U256(1000)

    s3 = s1.model_copy(update={"total": 5000})
    assert s3.total == U256(5000)

    s4 = s1.model_validate(s1.model_dump() | {"total": 5000})
    assert s4.total == U256(5000)


def test_numeric_field_validation() -> None:
    """Test field-level validation with numeric types."""
    from pydantic import field_validator

    class Contract(BaseModel):  # type: ignore[no-any-unimported]
        gas_limit: U256

        @field_validator("gas_limit")
        @classmethod
        def validate_gas(cls, v: U256) -> U256:
            if int(v) < 21000:
                raise ValueError("Gas limit too low (minimum 21000)")
            if int(v) > 10_000_000:
                raise ValueError("Gas limit too high")
            return v

    c = Contract(gas_limit=30000)
    assert c.gas_limit == U256(30000)

    with pytest.raises(ValidationError) as exc:
        Contract(gas_limit=20999)
    assert "Gas limit too low" in str(exc.value)

    with pytest.raises(ValidationError) as exc:
        Contract(gas_limit=10_000_001)
    assert "Gas limit too high" in str(exc.value)
