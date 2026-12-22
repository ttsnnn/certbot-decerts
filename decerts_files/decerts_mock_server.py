"""Mock DeCerts server for local testing.

Simulates a decentralized certificate authority that issues Delegation Certificates (DeCerts) instead of standard TLS certificates.
"""

import datetime
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class DeCertsMockServer:
    """Simulates a DeCerts node that issues delegation certificates."""

    def __init__(self) -> None:
        self._issued_certs: dict[str, dict] = {}
        self._registered_identities: dict[str, dict] = {}
        logger.info("DeCerts mock server initialized")

    def register_identity(self, public_key_pem: str, identifier: str) -> dict:
        """Register a new DeCerts identity.
        Instead of email + TOS, DeCerts uses a public key as identity."""

        if identifier in self._registered_identities:
            logger.info("Identity %s already registered", identifier)
            return self._registered_identities[identifier]

        identity = {
            "identifier": identifier,
            "public_key": public_key_pem,
            "registered_at": datetime.datetime.now().isoformat(),
            "status": "valid",
        }
        self._registered_identities[identifier] = identity
        logger.info("Registered new DeCerts identity: %s", identifier)
        return identity

    def request_delegation(self, identifier: str, delegator: str) -> dict:
        """Request a delegation certificate.Instead of proving domain ownership,
        the requester proves they have been delegated authority by delegator."""

        challenge_token = f"decerts-token-{identifier}-{delegator}"
        delegation_request = {
            "identifier": identifier,
            "delegator": delegator,
            "status": "pending",
            "challenge": {
                "type": "decerts-01",
                "token": challenge_token,
            },
            "requested_at": datetime.datetime.now().isoformat(),
        }
        logger.info("Delegation request created for %s from %s", identifier, delegator)
        return delegation_request

    def verify_delegation_proof(self, token: str, proof: str) -> bool:
        """Verify delegation proof.Instead of checking HTTP files
        or DNS records, verifies the delegation proof directly."""

        expected_proof = f"decerts-proof-{token}"
        verified = proof == expected_proof
        if verified:
            logger.info("Delegation proof verified for token: %s", token)
        else:
            logger.warning("Delegation proof FAILED for token: %s", token)
        return verified

    def issue_delegation_certificate(
        self, identifier: str, delegator: str
    ) -> Optional[dict]:
        """Issue a delegation certificate.
        Instead of CA signing with its key,
        the DeCerts network collectively confirms the delegation."""

        if identifier not in self._registered_identities:
            logger.error("Identity %s not registered", identifier)
            return None

        cert = {
            "identifier": identifier,
            "delegator": delegator,
            "issued_at": datetime.datetime.now().isoformat(),
            "expires_at": (
                datetime.datetime.now() + datetime.timedelta(days=90)
            ).isoformat(),
            "status": "valid",
            "type": "delegation-certificate",
            "confirmation": f"mock-blockchain-tx-{identifier}-{delegator}",
        }
        self._issued_certs[identifier] = cert
        logger.info("Issued DeCerts delegation certificate for %s", identifier)
        return cert

    def get_certificate(self, identifier: str) -> Optional[dict]:
        """Retrieve an issued delegation certificate."""

        return self._issued_certs.get(identifier)


# Global mock server instance
DECERTS_SERVER = DeCertsMockServer()
