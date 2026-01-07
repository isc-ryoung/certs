# SSL Certificate Generator for InterSystems IRIS 

Generate SSL/TLS certificates for secure TCP connections in InterSystems IRIS. This tool creates a complete certificate chain including CA, server, and client certificates suitable for Business Services and Operations.
## Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
  - [Configuration File Structure](#configuration-file-structure)
  - [Configuration Options](#configuration-options)
- [Usage Examples](#usage-examples)
  - [Example 1: Create Production Certificates](#example-1-create-production-certificates)
  - [Example 2: Create Multiple Environment Certificates](#example-2-create-multiple-environment-certificates)
  - [Example 3: Custom Output Directory](#example-3-custom-output-directory)
  - [Example 4: Override Defaults for Specific Certificate](#example-4-override-defaults-for-specific-certificate)
- [InterSystems IRIS Configuration](#intersystems-iris-configuration)
  - [Step 1: Create SSL/TLS Configurations](#step-1-create-ssltls-configurations)
  - [Step 2: Configure Business Service](#step-2-configure-business-service)
  - [Step 3: Configure Business Operation](#step-3-configure-business-operation)
  - [Verification](#verification)
  - [Testing Setup](#testing-setup)
- [Certificate Details](#certificate-details)
- [Security Notes](#security-notes)
- [Troubleshooting](#troubleshooting)
- [Command-Line Reference](#command-line-reference)
- [License](#license)
## Features

- **Self-signed CA certificate** - Acts as your own certificate authority
- **Server certificate** - For Business Service (receives HL7 connections)
- **Client certificate** - For Business Operation (initiates HL7 connections)
- **Configurable attributes** - JSON-based configuration for easy customization
- **Named certificate sets** - Generate multiple certificate sets using different config files

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

Generate certificates using the example configuration:

```bash
python generate_hl7_certificates.py config_example.json
```

This creates certificates in the `certificates/` directory:
- `config_example-ca-cert.pem` / `config_example-ca-key.pem`
- `config_example-server-cert.pem` / `config_example-server-key.pem`
- `config_example-client-cert.pem` / `config_example-client-key.pem`

## Configuration

### Configuration File Structure

```json
{
  "defaults": {
    "country": "US",
    "state": "MA",
    "locality": "Boston",
    "organization": "InterSystems"
  },
  "ca": {
    "common_name": "HL7 Certificate Authority",
    "validity_days": 3650
  },
  "server": {
    "common_name": "hl7-server.local",
    "hostname": "hl7-server.local",
    "alternative_names": ["*.local", "localhost"],
    "ip_addresses": ["127.0.0.1"],
    "validity_days": 730
  },
  "client": {
    "common_name": "HL7 Business Operation",
    "validity_days": 730
  }
}
```

### Configuration Options

**defaults** - Shared values applied to all certificates (can be overridden per certificate)
- `country` - Two-letter country code (e.g., "US")
- `state` - State or province name
- `locality` - City or locality name
- `organization` - Organization name

**ca** - Certificate Authority settings
- `common_name` - CA identifier (must be unique)
- `validity_days` - Certificate lifetime in days (default: 3650 = 10 years)

**server** - Server certificate settings (Business Service)
- `common_name` - Server identifier (typically hostname)
- `hostname` - Primary hostname for the server
- `alternative_names` - List of alternative DNS names
- `ip_addresses` - List of IP addresses
- `validity_days` - Certificate lifetime in days (default: 730 = 2 years)

**client** - Client certificate settings (Business Operation)
- `common_name` - Client identifier
- `validity_days` - Certificate lifetime in days (default: 730 = 2 years)

## Usage Examples

### Example 1: Create Production Certificates

1. Create a production configuration file:

```bash
# Copy the example config
cp config_example.json production.json
```

2. Edit `production.json`:

```json
{
  "defaults": {
    "country": "US",
    "state": "MA",
    "locality": "Boston",
    "organization": "InterSystems"
  },
  "ca": {
    "common_name": "InterSystems CA",
    "validity_days": 3650
  },
  "server": {
    "common_name": "iris-prod.intersystems.com",
    "hostname": "iris-prod.intersystems.com",
    "alternative_names": ["iris-prod", "localhost"],
    "ip_addresses": ["10.0.1.100", "127.0.0.1"],
    "validity_days": 730
  },
  "client": {
    "common_name": "HL7 Sender - Production",
    "validity_days": 730
  }
}
```

3. Generate certificates:

```bash
python generate_hl7_certificates.py production.json
```

Output:
```
certificates/production-ca-cert.pem
certificates/production-ca-key.pem
certificates/production-server-cert.pem
certificates/production-server-key.pem
certificates/production-client-cert.pem
certificates/production-client-key.pem
```

### Example 2: Create Multiple Environment Certificates

Create separate certificate sets for different environments:

```bash
# Development environment
python generate_hl7_certificates.py dev.json

# Staging environment
python generate_hl7_certificates.py staging.json

# Production environment
python generate_hl7_certificates.py production.json
```

Each generates its own set with appropriate naming:
- `dev-server-cert.pem`, `dev-client-cert.pem`, etc.
- `staging-server-cert.pem`, `staging-client-cert.pem`, etc.
- `production-server-cert.pem`, `production-client-cert.pem`, etc.

### Example 3: Custom Output Directory

```bash
python generate_hl7_certificates.py production.json -o /path/to/secure/certs
```

### Example 4: Override Defaults for Specific Certificate

If one certificate needs different organizational details:

```json
{
  "defaults": {
    "country": "US",
    "organization": "InterSystems"
  },
  "server": {
    "organization": "InterSystems - IT Department",
    "common_name": "hl7-server.local",
    "hostname": "hl7-server.local",
    "validity_days": 730
  }
}
```

## InterSystems IRIS Configuration

### Step 1: Create SSL/TLS Configurations

First, create SSL/TLS Configuration objects in the Management Portal:

#### Server SSL/TLS Configuration (for Business Service)

1. Navigate to: **System Administration > Security > SSL/TLS Configurations**
2. Click **Create New SSL/TLS Configuration**
3. Configure the server settings:
   - **Configuration Name**: `HL7-Server-TLS` (or your preferred name)
   - **Type**: Select **Server**
   - **Certificate file**: Browse to `production-server-cert.pem`
   - **Private key file**: Browse to `production-server-key.pem`
   - **Private key password**: Leave blank (if key is not encrypted)
   - **File containing trusted Certificate Authority certificate(s)**: Browse to `production-ca-cert.pem`
   - **Client certificate verification**: Select **Require** (for mutual TLS authentication)
     - This ensures that connecting clients must present a valid certificate signed by your CA
     - Alternatively, select **Request** to make client certificates optional
4. Click **Save**

#### Client SSL/TLS Configuration (for Business Operation)

1. Navigate to: **System Administration > Security > SSL/TLS Configurations**
2. Click **Create New SSL/TLS Configuration**
3. Configure the client settings:
   - **Configuration Name**: `HL7-Client-TLS` (or your preferred name)
   - **Type**: Select **Client**
   - **Certificate file**: Browse to `production-client-cert.pem`
   - **Private key file**: Browse to `production-client-key.pem`
   - **Private key password**: Leave blank (if key is not encrypted)
   - **File containing trusted Certificate Authority certificate(s)**: Browse to `production-ca-cert.pem`
     - This allows the client to verify the server's certificate is signed by your trusted CA
   - **Server certificate verification**: Select **Require** (recommended)
     - This ensures the client verifies the server's certificate against the CA
     - This provides protection against man-in-the-middle attacks
4. Click **Save**

### Step 2: Configure Business Service

1. Navigate to your Production in the Management Portal
2. Open your **HL7 TCP Business Service** configuration
3. In the **Connection Settings** section:
   - **SSL Config**: Select `HL7-Server-TLS` (the server configuration created above)
   - Enable any other SSL-related settings as needed
4. Click **Apply** and restart the Business Service

### Step 3: Configure Business Operation

1. Navigate to your Production in the Management Portal
2. Open your **HL7 TCP Business Operation** configuration
3. In the **Connection Settings** section:
   - **SSL Config**: Select `HL7-Client-TLS` (the client configuration created above)
   - Enable any other SSL-related settings as needed
4. Click **Apply** and restart the Business Operation

### Verification

To verify your SSL/TLS configuration is working correctly:

1. **Test the Client SSL/TLS Configuration**
   - Navigate to: **System Administration > Security > SSL/TLS Configurations**
   - Open your `HL7-Client-TLS` configuration
   - Click the **Test** button
   - Enter the hostname: `localhost` (or `127.0.0.1`)
   - Enter the port number of your Business Service (e.g., `9500`)
   - Click **Test Connection**
   - You should see a success message indicating the SSL/TLS handshake completed

2. **Check for Success**
   - If the test passes, your certificates are correctly configured
   - Both the client and server certificates are trusted by the CA
   - The SSL/TLS connection can be established

3. **If the Test Fails**
   - Check the error message for details (certificate verification, hostname mismatch, etc.)
   - Verify the Business Service is running and listening on the specified port
   - Ensure the CA certificate is properly configured in both SSL/TLS configurations

### Testing Setup

For local testing of SSL/TLS certificates on a single IRIS instance:

#### Business Service Configuration (Receiver)

1. In your **HL7 TCP Business Service** settings:
   - **Port**: Choose an available port (e.g., `9500`, `9600`, or `10000`)
   - **Bind to Address**: Leave blank to listen on all interfaces, or use `127.0.0.1` for localhost only
   - **SSL Config**: `HL7-Server-TLS`

#### Business Operation Configuration (Sender)

1. In your **HL7 TCP Business Operation** settings:
   - **Host**: `localhost` (or `127.0.0.1`)
   - **Port**: Same port as the Business Service (e.g., `9500`)
   - **SSL Config**: `HL7-Client-TLS`

#### Important Notes for Testing

- Ensure your server certificate includes `localhost` in the Subject Alternative Names:
  ```json
  "hostname": "hl7-server.local",
  "alternative_names": ["*.local", "localhost"],
  "ip_addresses": ["127.0.0.1"]
  ```
- The example configuration (`config_example.json`) already includes these values for testing
- Send a test HL7 message through the Business Operation to verify the SSL/TLS connection
- To see detailed SSL handshake messages, enable REDBUG and check the `messages.log` file

#### Production Configuration

For production environments connecting between different servers:
- **Business Service**: Configure the actual hostname/IP and port where your service listens
- **Business Operation**: Configure the remote server's hostname/IP and port
- Ensure the server certificate's `hostname` and `alternative_names` match the actual server name
- Update `ip_addresses` if connecting by IP address

## Certificate Details

- **Key Size**: 2048-bit RSA
- **Signature Algorithm**: SHA-256
- **Format**: PEM (Privacy Enhanced Mail)
- **CA Certificate**: Self-signed, can sign other certificates
- **Server Certificate**: 
  - Extended Key Usage: Server Authentication
  - Includes Subject Alternative Names (SAN)
- **Client Certificate**: 
  - Extended Key Usage: Client Authentication

## Security Notes

1. **Keep private keys secure** - Never commit `*-key.pem` files to version control
2. **Use different CAs for different environments** - Don't reuse production CA in dev/test
3. **Rotate certificates before expiration** - Set calendar reminders based on `validity_days`
4. **Secure file permissions** - Restrict access to certificate files on server:
   ```bash
   chmod 600 *-key.pem
   chmod 644 *-cert.pem
   ```

## Troubleshooting

### Certificate Verification Failed
- Ensure the CA certificate is configured on both Business Service and Operation
- Verify hostnames match between certificate and connection settings
- Check certificate expiration dates

### Connection Refused
- Verify SSL/TLS is enabled on both endpoints
- Check firewall rules allow the TCP port
- Confirm correct certificate and key files are specified

## Command-Line Reference

```bash
usage: generate_hl7_certificates.py [-h] [-o OUTPUT_DIR] config

Generate SSL certificates for InterSystems IRIS HL7 TCP connections

positional arguments:
  config                Path to JSON configuration file (e.g., config_example.json)

optional arguments:
  -h, --help            show this help message and exit
  -o OUTPUT_DIR, --output-dir OUTPUT_DIR
                        Output directory for certificates (default: certificates)
```

## License

This tool uses the cryptography library for certificate generation.
