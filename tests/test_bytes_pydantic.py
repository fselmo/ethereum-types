"""
Tests for pydantic integration with ethereum bytes types.
"""

import json

import pytest

from ethereum_types.bytes import (
    Bytes,
    Bytes0,
    Bytes1,
    Bytes4,
    Bytes8,
    Bytes20,
    Bytes32,
    Bytes48,
    Bytes64,
    Bytes96,
    Bytes256,
)

# Skip entire module if pydantic is not installed
pytest.importorskip("pydantic")

from pydantic import (  # type: ignore[import-not-found] # noqa: E402
    BaseModel,
    ValidationError,
)


def test_bytes_types_in_pydantic_models() -> None:
    """Test that ethereum bytes types work in pydantic models."""

    class Model(BaseModel):  # type: ignore[no-any-unimported]
        b1_val: Bytes1
        b4_val: Bytes4
        b8_val: Bytes8
        b20_val: Bytes20
        b32_val: Bytes32

    # Test initialization with bytes
    m = Model(
        b1_val=b"\x01",
        b4_val=b"\x01\x02\x03\x04",
        b8_val=b"\x01" * 8,
        b20_val=b"\x00" * 20,
        b32_val=b"\xff" * 32,
    )

    assert isinstance(m.b1_val, Bytes1)
    assert isinstance(m.b4_val, Bytes4)
    assert isinstance(m.b8_val, Bytes8)
    assert isinstance(m.b20_val, Bytes20)
    assert isinstance(m.b32_val, Bytes32)

    assert m.b1_val == b"\x01"
    assert m.b4_val == b"\x01\x02\x03\x04"
    assert m.b8_val == b"\x01" * 8
    assert m.b20_val == b"\x00" * 20
    assert m.b32_val == b"\xff" * 32


def test_bytes_hex_string_conversion() -> None:
    """Test that hex strings are converted to bytes types."""

    class Model(BaseModel):  # type: ignore[no-any-unimported]
        address: Bytes20
        hash: Bytes32
        small: Bytes4

    # Test with 0x prefix
    m1 = Model(
        address="0x" + "00" * 20,
        hash="0x" + "ff" * 32,
        small="0x01020304",
    )

    assert m1.address == b"\x00" * 20
    assert m1.hash == b"\xff" * 32
    assert m1.small == b"\x01\x02\x03\x04"

    # Test without 0x prefix
    m2 = Model(
        address="00" * 20,
        hash="ff" * 32,
        small="01020304",
    )

    assert m2.address == b"\x00" * 20
    assert m2.hash == b"\xff" * 32
    assert m2.small == b"\x01\x02\x03\x04"


def test_bytes_integer_conversion() -> None:
    """Test that integers are converted to bytes types."""

    class Model(BaseModel):  # type: ignore[no-any-unimported]
        value8: Bytes8
        value32: Bytes32

    m = Model(
        value8=0x0102030405060708,
        value32=0x1234567890ABCDEF,
    )

    assert m.value8 == b"\x01\x02\x03\x04\x05\x06\x07\x08"
    assert m.value32 == b"\x00" * 24 + b"\x12\x34\x56\x78\x90\xab\xcd\xef"


def test_bytes_list_conversion() -> None:
    """Test that lists/tuples of integers are converted to bytes types."""

    class Model(BaseModel):  # type: ignore[no-any-unimported]
        value: Bytes4

    m1 = Model(value=[1, 2, 3, 4])
    assert m1.value == b"\x01\x02\x03\x04"

    m2 = Model(value=(255, 254, 253, 252))
    assert m2.value == b"\xff\xfe\xfd\xfc"


def test_bytes_length_validation() -> None:
    """Test that incorrect lengths raise ValidationError."""

    class Model(BaseModel):  # type: ignore[no-any-unimported]
        value: Bytes8

    # Valid length
    m = Model(value=b"\x00" * 8)
    assert len(m.value) == 8

    # Too short
    with pytest.raises(ValidationError) as exc_info:
        Model(value=b"\x00" * 7)
    assert "expected 8 bytes but got 7" in str(exc_info.value)

    # Too long
    with pytest.raises(ValidationError) as exc_info:
        Model(value=b"\x00" * 9)
    assert "expected 8 bytes but got 9" in str(exc_info.value)


def test_bytes_json_serialization() -> None:
    """Test JSON serialization of bytes types in pydantic models."""

    class Model(BaseModel):  # type: ignore[no-any-unimported]
        small: Bytes1
        medium: Bytes8
        large: Bytes32

    m = Model(
        small=b"\x0a",
        medium=b"\x01\x02\x03\x04\x05\x06\x07\x08",
        large=b"\xff" * 32,
    )

    # Test model_dump_json serializes to hex strings
    json_str = m.model_dump_json()
    data = json.loads(json_str)

    assert data["small"] == "0x0a"
    assert data["medium"] == "0x0102030405060708"
    assert data["large"] == "0x" + "ff" * 32

    # Test round-trip
    m2 = Model.model_validate(data)
    assert m2.small == m.small
    assert m2.medium == m.medium
    assert m2.large == m.large


def test_all_fixed_bytes_types() -> None:
    """Test all fixed bytes types work with pydantic."""

    class AllBytes(BaseModel):  # type: ignore[no-any-unimported]
        b0: Bytes0
        b1: Bytes1
        b4: Bytes4
        b8: Bytes8
        b20: Bytes20
        b32: Bytes32
        b48: Bytes48
        b64: Bytes64
        b96: Bytes96
        b256: Bytes256

    m = AllBytes(
        b0=b"",
        b1=b"\x01",
        b4=b"\x00" * 4,
        b8=b"\x00" * 8,
        b20=b"\x00" * 20,
        b32=b"\x00" * 32,
        b48=b"\x00" * 48,
        b64=b"\x00" * 64,
        b96=b"\x00" * 96,
        b256=b"\x00" * 256,
    )

    assert len(m.b0) == 0
    assert len(m.b1) == 1
    assert len(m.b4) == 4
    assert len(m.b8) == 8
    assert len(m.b20) == 20
    assert len(m.b32) == 32
    assert len(m.b48) == 48
    assert len(m.b64) == 64
    assert len(m.b96) == 96
    assert len(m.b256) == 256


def test_bytes_type_operations() -> None:
    """Test that bytes operations work on values from pydantic models."""

    class Data(BaseModel):  # type: ignore[no-any-unimported]
        hash1: Bytes32
        hash2: Bytes32
        address: Bytes20

    d = Data(
        hash1="0x" + "aa" * 32,
        hash2="0x" + "bb" * 32,
        address="0x" + "cc" * 20,
    )

    # Concatenation
    combined = d.hash1 + d.hash2
    assert len(combined) == 64
    assert combined[:32] == b"\xaa" * 32
    assert combined[32:] == b"\xbb" * 32

    # Slicing
    assert d.hash1[:4] == b"\xaa" * 4
    assert d.address[-4:] == b"\xcc" * 4

    # Comparison
    assert d.hash1 != d.hash2
    assert d.hash1 == Bytes32(b"\xaa" * 32)

    # Iteration
    for byte in d.address[:4]:
        assert byte == 0xCC

    # Contains
    assert b"\xaa" in d.hash1
    assert b"\xdd" not in d.hash2


def test_model_copy_with_bytes_types() -> None:
    """Test that model_copy works correctly with bytes types."""

    class State(BaseModel):  # type: ignore[no-any-unimported]
        nonce: Bytes8
        root: Bytes32

    s1 = State(nonce=b"\x00" * 8, root=b"\xff" * 32)

    s2 = s1.model_copy(update={"nonce": b"\x01" * 8})
    assert s1.nonce == Bytes8(b"\x00" * 8)
    assert s2.nonce == Bytes8(b"\x01" * 8)
    assert s2.root == Bytes32(b"\xff" * 32)


def test_bytes_field_validation() -> None:
    """Test field-level validation with bytes types."""
    from pydantic import field_validator

    class Transaction(BaseModel):  # type: ignore[no-any-unimported]
        to: Bytes20
        data: Bytes

        @field_validator("to")
        @classmethod
        def validate_address(cls, v: Bytes20) -> Bytes20:
            if v == b"\x00" * 20:
                raise ValueError("Cannot send to zero address")
            return v

    # Valid address
    tx = Transaction(to="0x" + "11" * 20, data=b"hello")
    assert tx.to == Bytes20(b"\x11" * 20)

    # Zero address should fail
    with pytest.raises(ValidationError) as exc:
        Transaction(to=b"\x00" * 20, data=b"test")
    assert "Cannot send to zero address" in str(exc.value)


def test_regular_bytes_type() -> None:
    """Test that regular Bytes (variable length) works in pydantic."""

    class Message(BaseModel):  # type: ignore[no-any-unimported]
        payload: Bytes

    # Different lengths should all work
    m1 = Message(payload=b"short")
    assert m1.payload == b"short"

    m2 = Message(payload=b"a" * 1000)
    assert len(m2.payload) == 1000

    # Note: Regular bytes type doesn't have our custom pydantic conversion,
    # so hex strings are treated as UTF-8 strings
    m3 = Message(payload=b"Hello")
    assert m3.payload == b"Hello"

    # Empty bytes
    m4 = Message(payload=b"")
    assert m4.payload == b""