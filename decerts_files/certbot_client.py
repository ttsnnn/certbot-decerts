"""
Certbot client running on CDN (EC2 #1).
Requests delegation certificate from Website/CA (EC2 #2).
Saves both certificate and private key for Nginx HTTPS.
"""
import requests

DECERTS_CA_URL = "http://3.96.66.88:8080"
CDN_IDENTIFIER = "cdn.tetiana.duckdns.org"
DELEGATOR = "root-delegator"

def request_delegation_certificate():
    print("=== Modified Certbot running on CDN (EC2 #1) ===")
    print(f"Requesting DeCert from Website/CA at {DECERTS_CA_URL}")
    print()

    print("Step 1: Registering CDN identity with CA...")
    result = requests.post(f"{DECERTS_CA_URL}/register", json={
        "public_key_pem": "cdn-public-key",
        "identifier": CDN_IDENTIFIER
    }).json()
    print(f"  Status: {result.get('status')}")

    print("Step 2: Requesting delegation...")
    result = requests.post(f"{DECERTS_CA_URL}/request_delegation", json={
        "identifier": CDN_IDENTIFIER,
        "delegator": DELEGATOR
    }).json()
    token = result["challenge"]["token"]
    print(f"  Challenge type: {result['challenge']['type']}")
    print(f"  Token: {token}")

    print("Step 3: Answering DeCerts01 challenge...")
    proof = f"decerts-proof-{token}"
    result = requests.post(f"{DECERTS_CA_URL}/verify_proof", json={
        "token": token,
        "proof": proof
    }).json()
    print(f"  Verified: {result.get('verified')}")

    print("Step 4: Issuing delegation certificate...")
    result = requests.post(f"{DECERTS_CA_URL}/issue_certificate", json={
        "identifier": CDN_IDENTIFIER,
        "delegator": DELEGATOR
    }).json()

    print()
    print("=== DeCert received by CDN ===")
    print(f"Identifier: {result.get('identifier')}")
    print(f"Delegate:   {result.get('delegate')}")
    print(f"Status:     {result.get('status')}")
    print(f"Issued at:  {result.get('issued_at')}")
    print(f"Expires at: {result.get('expires_at')}")

    cert_pem = result.get('x509_pem', '')
    key_pem = result.get('x509_key', '')

    if cert_pem:
        with open('/home/ubuntu/decert.pem', 'w') as f:
            f.write(cert_pem)
        print("\nCertificate saved to /home/ubuntu/decert.pem")

    if key_pem:
        with open('/home/ubuntu/decert.key', 'w') as f:
            f.write(key_pem)
        print("Private key saved to /home/ubuntu/decert.key")

    if cert_pem:
        print()
        print("=== X.509 DeCert ===")
        print(cert_pem[:100] + "...")

if __name__ == "__main__":
    request_delegation_certificate()