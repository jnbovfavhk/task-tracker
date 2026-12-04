from app.application.auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    decode_token,
)


def test_password_hash_and_verify():
    """Хеширование и проверка пароля"""
    hashed = get_password_hash("secret")
    assert verify_password("secret", hashed)
    assert not verify_password("wrong", hashed)


def test_access_token_roundtrip():
    """Создание и декодирование токена"""
    token = create_access_token({"sub": "user-id", "email": "a@b.com"})
    payload = decode_token(token)
    assert payload["sub"] == "user-id"
    assert payload["email"] == "a@b.com"


def test_decode_invalid_token():
    """Декодирование невалидного токена возвращает None"""
    assert decode_token("invalid-token") is None