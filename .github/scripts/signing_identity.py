"""Build the same anonymous X.509 certificate from the owner's PKCS#8 key.

Certificate subject, dates, serial algorithm and signature algorithm are part
of Android's update identity. Never change them for existing installations.
"""
import base64
import datetime as dt
import os
import sys
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID


def certificate(key):
    if not isinstance(key, rsa.RSAPrivateKey) or key.key_size < 3072:
        raise ValueError('Expected an RSA key of at least 3072 bits')
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'streaks-gphotos')])
    public = key.public_key()
    # RSA PKCS#1 v1.5 signatures are deterministic. No per-build timestamps.
    return (x509.CertificateBuilder().subject_name(name).issuer_name(name)
            .public_key(public).serial_number(1)
            .not_valid_before(dt.datetime(2025, 1, 1, tzinfo=dt.timezone.utc))
            .not_valid_after(dt.datetime(2075, 1, 1, tzinfo=dt.timezone.utc))
            .sign(key, hashes.SHA256()))


def main(folder):
    os.umask(0o077)
    try:
        raw = base64.b64decode(os.environ.pop('STREAKS_SIGNING_KEY').strip(), validate=True)
        key = serialization.load_der_private_key(raw, password=None)
        cert = certificate(key)
    except Exception:
        raise SystemExit('Invalid STREAKS_SIGNING_KEY. Restore the original private key.') from None
    with (folder/'signer.pk8').open('xb') as stream:
        stream.write(key.private_bytes(serialization.Encoding.DER,
                                       serialization.PrivateFormat.PKCS8,
                                       serialization.NoEncryption()))
    (folder/'signer.der').write_bytes(cert.public_bytes(serialization.Encoding.DER))
    print(cert.fingerprint(hashes.SHA256()).hex())


if __name__ == '__main__':
    main(Path(sys.argv[1]))
