"""
Generate SSL certificates for InterSystems IRIS HL7 TCP connections.
Creates:
- CA certificate and key (self-signed)
- Server certificate and key (for Business Service)
- Client certificate and key (for Business Operation)
"""

from cryptography import x509
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
import datetime
import os
import json
import argparse
import ipaddress


def generate_private_key():
    """Generate a 2048-bit RSA private key."""
    return rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )


def generate_ca_certificate(ca_key, config):
    """Generate a self-signed CA certificate."""
    defaults = config.get('defaults', {})
    ca_config = config['ca']
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, ca_config.get('country', defaults.get('country', 'US'))),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, ca_config.get('state', defaults.get('state', 'State'))),
        x509.NameAttribute(NameOID.LOCALITY_NAME, ca_config.get('locality', defaults.get('locality', 'City'))),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, ca_config.get('organization', defaults.get('organization', 'Organization'))),
        x509.NameAttribute(NameOID.COMMON_NAME, ca_config['common_name']),
    ])
    
    cert = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        issuer
    ).public_key(
        ca_key.public_key()
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.datetime.utcnow()
    ).not_valid_after(
        datetime.datetime.utcnow() + datetime.timedelta(days=ca_config['validity_days'])
    ).add_extension(
        x509.BasicConstraints(ca=True, path_length=0),
        critical=True,
    ).add_extension(
        x509.KeyUsage(
            digital_signature=True,
            key_cert_sign=True,
            crl_sign=True,
            key_encipherment=False,
            content_commitment=False,
            data_encipherment=False,
            key_agreement=False,
            encipher_only=False,
            decipher_only=False,
        ),
        critical=True,
    ).sign(ca_key, hashes.SHA256(), default_backend())
    
    return cert


def generate_server_certificate(server_key, ca_cert, ca_key, config):
    """Generate a server certificate signed by the CA (for Business Service)."""
    defaults = config.get('defaults', {})
    server_config = config['server']
    subject = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, server_config.get('country', defaults.get('country', 'US'))),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, server_config.get('state', defaults.get('state', 'State'))),
        x509.NameAttribute(NameOID.LOCALITY_NAME, server_config.get('locality', defaults.get('locality', 'City'))),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, server_config.get('organization', defaults.get('organization', 'Organization'))),
        x509.NameAttribute(NameOID.COMMON_NAME, server_config['common_name']),
    ])
    
    cert = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        ca_cert.subject
    ).public_key(
        server_key.public_key()
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.datetime.utcnow()
    ).not_valid_after(
        datetime.datetime.utcnow() + datetime.timedelta(days=server_config['validity_days'])
    ).add_extension(
        x509.SubjectAlternativeName(
            [x509.DNSName(server_config['hostname'])] +
            [x509.DNSName(name) for name in server_config.get('alternative_names', [])] +
            [x509.IPAddress(ipaddress.IPv4Address(ip)) for ip in server_config.get('ip_addresses', [])]
        ),
        critical=False,
    ).add_extension(
        x509.BasicConstraints(ca=False, path_length=None),
        critical=True,
    ).add_extension(
        x509.KeyUsage(
            digital_signature=True,
            key_encipherment=True,
            key_cert_sign=False,
            crl_sign=False,
            content_commitment=False,
            data_encipherment=False,
            key_agreement=False,
            encipher_only=False,
            decipher_only=False,
        ),
        critical=True,
    ).add_extension(
        x509.ExtendedKeyUsage([
            ExtendedKeyUsageOID.SERVER_AUTH,
        ]),
        critical=True,
    ).sign(ca_key, hashes.SHA256(), default_backend())
    
    return cert


def generate_client_certificate(client_key, ca_cert, ca_key, config):
    defaults = config.get('defaults', {})
    client_config = config['client']
    subject = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, client_config.get('country', defaults.get('country', 'US'))),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, client_config.get('state', defaults.get('state', 'State'))),
        x509.NameAttribute(NameOID.LOCALITY_NAME, client_config.get('locality', defaults.get('locality', 'City'))),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, client_config.get('organization', defaults.get('organization', 'Organization'))
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, client_config['organization']),
        x509.NameAttribute(NameOID.COMMON_NAME, client_config['common_name']),
    ])
    
    cert = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        ca_cert.subject
    ).public_key(
        client_key.public_key()
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.datetime.utcnow()
    ).not_valid_after(client_config['validity_days'])
    ).add_extension(
        x509.BasicConstraints(ca=False, path_length=None),
        critical=True,
    ).add_extension(
        x509.KeyUsage(
            digital_signature=True,
            key_encipherment=True,
            key_cert_sign=False,
            crl_sign=False,
            content_commitment=False,
            data_encipherment=False,
            key_agreement=False,
            encipher_only=False,
            decipher_only=False,
        ),
        critical=True,
    ).add_extension(
        x509.ExtendedKeyUsage([
            ExtendedKeyUsageOID.CLIENT_AUTH,
        ]),
        critical=True,
    ).sign(ca_key, hashes.SHA256(), default_backend())
    
    return cert


def load_config(config_file):
    """Load configuration from JSON file."""
    with open(config_file, 'r') as f:
        return json.load(f)
    return cert


def save_private_key(key, filename):
    """Save private key to file in PEM format."""
    with open(filename, "wb") as f:
        f.write(key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        ))
    print(f"Saved: {filename}")


def save_certificate(cert, filename):
    """Save certificate to file in PEM format."""
    with open(filename, "wb") as f:
    parser = argparse.ArgumentParser(
        description='Generate SSL certificates for InterSystems IRIS HL7 TCP connections'
    )
    parser.add_argument(
        'config',
        help='Path to JSON configuration file (e.g., config_example.json)'
    )
    parser.add_argument(
        '-o', '--output-dir',
        default='certificates',
        help='Output directory for certificates (default: certificates)'
    )
    
    args = parser.parse_args()
    
    # Load configuration
    print(f"Loading configuration from: {args.config}")
    config = load_config(args.config)
    
    # Extract config name (without path and extension) for certificate naming
    config_basename = os.path.basename(args.config)
    config_name = os.path.splitext(config_basename)[0]
    
    output_dir = args.output_dir
    
    # Create output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created directory: {output_dir}")
    
    print("\n=== Generating CA Certificate ===")
    ca_key = generate_private_key()
    ca_cert = generate_ca_certificate(ca_key, config)
    save_private_key(ca_key, os.path.join(output_dir, f"{config_name}-ca-key.pem"))
    save_certificate(ca_cert, os.path.join(output_dir, f"{config_name}-ca-cert.pem"))
    
    print("\n=== Generating Server Certificate (Business Service) ===")
    server_key = generate_private_key()
    server_cert = generate_server_certificate(server_key, ca_cert, ca_key, config)
    save_private_key(server_key, os.path.join(output_dir, f"{config_name}-server-key.pem"))
    save_certificate(server_cert, os.path.join(output_dir, f"{config_name}-server-cert.pem"))
    
    print("\n=== Generating Client Certificate (Business Operation) ===")
    client_key = generate_private_key()
    client_cert = generate_client_certificate(client_key, ca_cert, ca_key, config)
    save_private_key(client_key, os.path.join(output_dir, f"{config_name}-client-key.pem"))
    save_certificate(client_cert, os.path.join(output_dir, f"{config_name}-client-cert.pem"))
    
    print("\n=== Certificate Generation Complete ===")
    print(f"\nAll certificates have been saved to the '{output_dir}' directory:")
    print(f"\nCA Files (Certificate Authority) - [{config_name}]:")
    print(f"  - {config_name}-ca-cert.pem: CA certificate (use this to verify server/client certs)")
    print(f"  - {config_name}-ca-key.pem: CA private key (keep secure)")
    print(f"\nServer Files (Business Service - receives connections) - [{config_name}]:")
    print(f"  - {config_name}-server-cert.pem: Server certificate")
    print(f"  - {config_name}-server-key.pem: Server private key")
    print(f"\nClient Files (Business Operation - initiates connections) - [{config_name}]:")
    print(f"  - {config_name}-client-cert.pem: Client certificate")
    print(f"  - {config_name}-client-key.pem: Client private key")
    print("\nConfiguration in InterSystems IRIS:")
    print(f"  Business Service: Use {config_name}-server-cert.pem + {config_name}-server-key.pem + {config_name}-ca-cert.pem")
    print(f"  Business Operation: Use {config_name}-client-cert.pem + {config_name}-client-key.pem + {config_name}-
    print("\nClient Files (Business Operation - initiates connections):")
    print("  - client-cert.pem: Client certificate")
    print("  - client-key.pem: Client private key")
    print("\nConfiguration in InterSystems IRIS:")
    print("  Business Service: Use server-cert.pem + server-key.pem + ca-cert.pem")
    print("  Business Operation: Use client-cert.pem + client-key.pem + ca-cert.pem")


if __name__ == "__main__":
    main()
