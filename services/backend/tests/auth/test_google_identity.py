import json
import time
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from api.auth.google_identity import GoogleIdTokenVerifier
from api.core.errors import ApiError
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from google.auth import crypt, exceptions, jwt

CLIENT = "fixture.apps.googleusercontent.com"


@pytest.fixture(scope="module")
def signing():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "test-only")])
    now = datetime.now(UTC)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=1))
        .sign(key, hashes.SHA256())
    )
    pem = key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    )
    return crypt.RSASigner.from_string(pem, key_id="test-key"), cert.public_bytes(
        serialization.Encoding.PEM
    ).decode()


def claims(**changes):
    now = int(time.time())
    return {
        **dict(
            iss="https://accounts.google.com",
            aud=CLIENT,
            sub="google-sub-test",
            iat=now - 1,
            exp=now + 300,
            email="New@Example.com",
            email_verified=True,
            name="Google Member",
        ),
        **changes,
    }


def verifier(cert):
    def certificates(*args, **kwargs):
        assert kwargs["timeout"] <= 10
        return SimpleNamespace(status=200, data=json.dumps({"test-key": cert}).encode())

    return GoogleIdTokenVerifier(
        SimpleNamespace(google_oauth_client_ids=CLIENT), request=certificates
    )


def test_official_verifier_checks_a_real_rsa_signature(signing):
    signer, cert = signing
    checker = verifier(cert)
    identity = checker.verify(jwt.encode(signer, claims()).decode())
    assert identity.subject == "google-sub-test" and identity.email == "new@example.com"
    checker.close()


@pytest.mark.parametrize(
    "changes",
    [
        {"aud": "attacker.apps.googleusercontent.com"},
        {"iss": "https://attacker.invalid"},
        {"exp": 1},
        {"email_verified": False},
        {"email_verified": "true"},
        {"sub": ""},
        {"email": "invalid"},
        {"sub": ["bad"]},
    ],
)
def test_invalid_signed_claims_are_rejected_without_echoing_token(signing, changes):
    signer, cert = signing
    token = jwt.encode(signer, claims(**changes)).decode()
    with pytest.raises(ApiError) as error:
        verifier(cert).verify(token)
    assert error.value.status == 401 and error.value.code == "INVALID_GOOGLE_TOKEN"
    assert token not in str(error.value.body())


def test_bad_signature_is_rejected(signing):
    _, cert = signing
    other = crypt.RSASigner.from_string(
        rsa.generate_private_key(public_exponent=65537, key_size=2048).private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        ),
        key_id="test-key",
    )
    with pytest.raises(ApiError) as error:
        verifier(cert).verify(jwt.encode(other, claims()).decode())
    assert error.value.code == "INVALID_GOOGLE_TOKEN"


def test_google_network_failure_is_retryable():
    def offline(*args, **kwargs):
        raise exceptions.TransportError("fixture unavailable")

    checker = GoogleIdTokenVerifier(
        SimpleNamespace(google_oauth_client_ids=CLIENT), request=offline
    )
    with pytest.raises(ApiError) as error:
        checker.verify("opaque-token-not-logged")
    assert error.value.status == 503 and error.value.retryable


def test_missing_google_config_is_explicit():
    checker = GoogleIdTokenVerifier(SimpleNamespace(google_oauth_client_ids=""))
    with pytest.raises(ApiError) as error:
        checker.verify("opaque-token-not-logged")
    assert error.value.code == "GOOGLE_NOT_CONFIGURED"
