"""Gera um certificado autoassinado para localhost, se ainda não existir."""
import datetime
import ipaddress
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID


def garantir_certificado(caminho_cert: str, caminho_chave: str) -> None:
    cert, chave = Path(caminho_cert), Path(caminho_chave)
    if cert.exists() and chave.exists():
        return

    chave_privada = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    nome = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "localhost")])
    agora = datetime.datetime.now(datetime.timezone.utc)

    certificado = (
        x509.CertificateBuilder()
        .subject_name(nome)
        .issuer_name(nome)  # autoassinado: emissor = titular
        .public_key(chave_privada.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(agora)
        .not_valid_after(agora + datetime.timedelta(days=365))
        # O cliente confere o hostname contra estes nomes
        .add_extension(x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.IPAddress(ipaddress.ip_address("127.0.0.1")),
        ]), critical=False)
        # Extensões exigidas pela validação estrita do Python 3.13+
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(chave_privada.public_key()),
                       critical=False)
        .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(
            chave_privada.public_key()), critical=False)
        .sign(chave_privada, hashes.SHA256())
    )

    cert.parent.mkdir(parents=True, exist_ok=True)
    chave.write_bytes(chave_privada.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.TraditionalOpenSSL,
        serialization.NoEncryption(),
    ))
    cert.write_bytes(certificado.public_bytes(serialization.Encoding.PEM))
