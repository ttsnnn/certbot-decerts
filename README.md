# Modifying Certbot for DeCerts Issuance

Research project focused on modifying the open-source [Certbot](https://github.com/certbot/certbot) client to support Delegation Certificate (DeCert) issuance based on the *Fine-grained CDN Delegation* research paper.

The project explores an alternative certificate delegation workflow in which domain owners can authorize Content Delivery Networks (CDNs) to serve content on their behalf using cryptographic delegation.

## Project Overview

Traditional TLS certificate issuance relies on Certificate Authorities (CAs) to validate domain ownership and issue certificates. This project investigates how Certbot can be adapted to support a delegation-based certificate issuance workflow.

The implementation introduces a custom ACME workflow, a DeCerts server, X.509 delegation certificates, and mutual TLS (mTLS) authentication.

## Research Background

The implementation is based on the research paper **"Fine-grained CDN Delegation"** by Ethan Thompson, Ali Sadeghi Jahromi, and Professor AbdelRahman Abdou.

Additional background research covered:

- Cryptographic fundamentals, including encryption, digital signatures, and hash functions.
- Authentication protocols and mutual authentication.
- X.509 certificates, Certificate Authorities, and TLS infrastructure.

## System Architecture

The prototype consists of three main entities:

### 1. Browser / Client

- Connects to the CDN over HTTPS.
- Presents a client certificate during the mutual TLS handshake.
- Uses certificate-based authentication.

### 2. CDN Server (AWS EC2 #1)

- Runs Nginx as an HTTPS reverse proxy.
- Uses the issued delegation certificate.
- Enforces mutual TLS by validating client certificates.
- Runs the modified Certbot client to communicate with the DeCerts server.

### 3. DeCerts Server (AWS EC2 #2)

- Handles identity registration and delegation requests.
- Processes DeCerts01 challenge responses.
- Verifies delegation proofs.
- Generates X.509 delegation certificates signed by a custom DeCerts Root CA.

## Certbot Modifications

Several components of the Certbot codebase were modified to support the delegation workflow.

| Component | Modifications |
|---|---|
| `acme/acme/messages.py` | Added the DeCerts identifier type and delegation request message. |
| `acme/acme/challenges.py` | Introduced the DeCerts01 challenge and response classes. |
| `acme/acme/client.py` | Modified order creation, challenge response, and certificate finalization methods. |
| `certbot/_internal/client.py` | Adapted client registration and certificate acquisition. |
| `certbot/_internal/storage.py` | Added storage for delegation certificate data. |
| `certbot/_internal/renewal.py` | Added delegation certificate expiration checks and renewal logic. |

### DeCerts01 Challenge

The custom challenge uses a cryptographic delegation proof based on:

`token + "." + base64(SHA256(public_key))`

This replaces the standard HTTP-01 and DNS-01 challenge flow in the modified implementation.

## DeCerts Server Components

The server-side implementation includes the following components:

- **`decerts_mock_server.py`** — simulates a DeCerts node and handles identity registration, delegation requests, proof verification, and certificate issuance.
- **`decerts_http_server.py`** — exposes the server functionality through an HTTP interface on port 8080.
- **`decerts_x509.py`** — generates X.509 delegation certificates signed by the custom Root CA.
- **`certbot_client.py`** — simulates the modified Certbot client and executes the delegation workflow.

The generated delegation certificate includes:

- Subject identifying the CDN.
- Issuer identifying the DeCerts Root CA.
- Subject Alternative Name extension.
- Custom delegation information containing the delegator, delegate, and delegated domains.

## Mutual TLS Authentication

Mutual TLS was configured on the CDN server using Nginx.

The browser presents a client certificate during the TLS handshake. Nginx verifies the certificate against the configured CA certificate before allowing the request to proceed.

The configuration uses:

- `ssl_certificate` — CDN server certificate.
- `ssl_certificate_key` — CDN private key.
- `ssl_client_certificate` — trusted client CA certificate.
- `ssl_verify_client on` — enables mandatory client certificate verification.

Requests without a valid client certificate are rejected.

## Certificate Management

A custom DeCerts Root CA was created using OpenSSL.

The CA was used to issue:

- A server certificate for the CDN.
- A client certificate for browser authentication.

The prototype also implements delegation certificate expiration checks. Renewal is triggered when a certificate has less than 30 days remaining before expiration.

## Technologies and Tools

- Python
- Certbot
- ACME protocol
- X.509 certificates
- OpenSSL
- Nginx
- Mutual TLS (mTLS)
- AWS EC2
- HTTP
- Cryptographic hashing (SHA-256)

## Key Contributions

- Modified the Certbot ACME workflow to support delegation certificate requests.
- Introduced a custom DeCerts01 challenge.
- Implemented a DeCerts server prototype.
- Generated X.509 delegation certificates with custom delegation information.
- Configured mutual TLS authentication using Nginx and OpenSSL.
- Implemented certificate expiration checks and renewal logic.
- Tested the delegation workflow across two AWS EC2 instances.

## Research Report

The project report documents the research background, system architecture, Certbot modifications, server-side implementation, mTLS configuration, and testing results.

## Academic Context

Research project conducted at **Carleton University**, Ottawa, Ontario, Canada, in 2026.

**Author:** Tetiana Matviichuk  
**Supervisor:** Professor AbdelRahman Abdou

Based on the research paper *Fine-grained CDN Delegation*.
