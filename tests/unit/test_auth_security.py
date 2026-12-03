import pytest

from src.auth.security import hash_password, verify_password


def test_password_is_hashed():
    password = "WeatherDashboard123!"

    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$2")


def test_password_verification_succeeds():
    password = "WeatherDashboard123!"

    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_wrong_password_fails():
    hashed = hash_password("WeatherDashboard123!")

    assert verify_password("WrongPassword123!", hashed) is False


def test_same_password_generates_different_hashes():
    password = "WeatherDashboard123!"

    hash_one = hash_password(password)
    hash_two = hash_password(password)

    assert hash_one != hash_two


def test_empty_password_is_rejected():
    with pytest.raises(ValueError):
        hash_password("")


def test_password_over_bcrypt_limit_is_rejected():
    with pytest.raises(ValueError):
        hash_password("a" * 73)