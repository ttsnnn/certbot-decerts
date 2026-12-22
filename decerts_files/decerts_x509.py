"""Generates real X.509 DeCerts delegation certificates signed by our CA."""
import datetime
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
import ipaddress

CA_CERT_PATH = "/home/ubuntu/ca/ca.crt"
CA_KEY_PATH = "/home/ubuntu/ca/ca.key"

def load_ca():
    with open(CA_CERT_PATH, "rb") as f:
        ca_cert = x509.load_pem_x509_certificate(f.read(), default_backend())
    with open(CA_KEY_PATH, "rb") as f:
        ca_key = serialization.load_pem_private_key(f.read(), password=None, backend=default_backend())
    return ca_cert, ca_key

def generate_decert(delegator: str, delegate: str, domains: list) -> tuple:
    """Returns (cert_pem, key_pem) both as bytes."""
    ca_cert, ca_key = load_ca()

    key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )

    subject = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, delegate),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "DeCerts Delegation"),
    ])

    san_list = []
    for domain in domains:
        try:
            san_list.append(x509.IPAddress(ipaddress.ip_address(domain)))
        except ValueError:
            san_list.append(x509.DNSName(domain))

    DELEGATION_INFO_OID = x509.ObjectIdentifier("1.3.6.1.4.1.99999.1")
    delegation_info = f"delegator={delegator};delegate={delegate};domains={','.join(domains)}"

    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(ca_cert.subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.now(datetime.UTC))
        .not_valid_after(datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=90))
        .add_extension(x509.SubjectAlternativeName(san_list), critical=False)
        .add_extension(
            x509.UnrecognizedExtension(
                DELEGATION_INFO_OID,
                delegation_info.encode()
            ),
            critical=False
        )
        .sign(ca_key, hashes.SHA256(), default_backend())
    )

    cert_pem = cert.public_bytes(serialization.Encoding.PEM)
    key_pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.TraditionalOpenSSL,
        serialization.NoEncryption()
    )

    return cert_pem, key_pem


if __name__ == "__main__":
    cert_pem, key_pem = generate_decert(
        delegator="root-delegator",
        delegate="cdn.tetiana.duckdns.org",
        domains=["root-delegator", "tetiana.duckdns.org", "cdn.tetiana.duckdns.org"]
    )
    print(cert_pem.decode())