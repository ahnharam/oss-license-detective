"""Authentication behavior tests."""

from src.auth import authenticate, hash_password, masked_username


def test_demo_credentials_authenticate() -> None:
    assert authenticate("detective", "license2026") is True


def test_username_is_normalized() -> None:
    assert authenticate("  DETECTIVE  ", "license2026") is True


def test_wrong_or_blank_credentials_fail() -> None:
    assert authenticate("detective", "wrong-password") is False
    assert authenticate("wrong-user", "license2026") is False
    assert authenticate("", "") is False


def test_hash_is_stable_and_username_is_bounded() -> None:
    assert len(hash_password("license2026")) == 64
    assert masked_username("x" * 100) == "x" * 24
    assert masked_username("   ") == "탐정"

