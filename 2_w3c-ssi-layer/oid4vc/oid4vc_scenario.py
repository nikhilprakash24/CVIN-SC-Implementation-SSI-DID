"""
WP 3.4 (P10): the X1 corridor endorsement and an X2-style operator licence,
issued over OpenID4VCI and presented over OpenID4VP to an RSU "gate verifier".

Claim names mirror cv2x-testbed/scenarios/toll_corridor.py (X1) and
verifiable-credentials/bench_sd_jwt.py (WP 2.2); not imported, because
toll_corridor.py needs web3 and a node. The licence schema is scenario-local
and synthetic.
"""

from __future__ import annotations

from typing import Any, Dict

from eth_account import Account

import oid4vc_common  # noqa: F401  (puts verifiable-credentials on sys.path)
from oid4vci_issuer import CredentialConfig, Oid4vciIssuer
from oid4vp_verifier import Oid4vpVerifier

CHAIN = "0x7a69"
MINISTRY_KEY = "0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d"  # Hardhat #1
GATE_KEY = "0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a"      # Hardhat #2
DMV_KEY = "0x7c852118294e51e653712a81e05800f419141751be58f605c371e15141b007a6"       # Hardhat #3
CORRIDOR_ID = "BC-HWY-99-NB"
ENDORSEMENT_CFG = "CorridorAccessEndorsement_dc_sd_jwt"
ENDORSEMENT_VCT = "urn:cvin:vct:CorridorAccessEndorsement:1"
LICENCE_CFG = "OperatorLicence_dc_sd_jwt"
LICENCE_VCT = "urn:cvin:vct:OperatorLicence:1"

ENDORSEMENT = CredentialConfig(ENDORSEMENT_CFG, ENDORSEMENT_VCT,
                               ["vehicleClass", "corridorId", "sponsorDid"], "corridor_endorsement")
LICENCE = CredentialConfig(LICENCE_CFG, LICENCE_VCT,
                           ["licenceClass", "jurisdiction", "givenName", "familyName", "birthDate"],
                           "operator_licence")


def did_of(key: str) -> str:
    return f"did:ethr:{CHAIN}:{Account.from_key(key).address}"


def endorsement_claims(vehicle_class: str = "car") -> Dict[str, Any]:
    return {"vehicleClass": vehicle_class, "corridorId": CORRIDOR_ID, "sponsorDid": did_of(DMV_KEY)}


def licence_claims() -> Dict[str, Any]:  # synthetic
    return {"licenceClass": "5", "jurisdiction": "CA-BC", "givenName": "Synthetic",
            "familyName": "Driver", "birthDate": "1990-01-01"}


def gate_dcql(with_licence: bool = False) -> Dict[str, Any]:
    creds = [{"id": "corridor", "format": "dc+sd-jwt", "meta": {"vct_values": [ENDORSEMENT_VCT]},
              "claims": [{"path": ["vehicleClass"]},
                         {"path": ["corridorId"], "values": [CORRIDOR_ID]}]}]
    if with_licence:
        creds.append({"id": "licence", "format": "dc+sd-jwt", "meta": {"vct_values": [LICENCE_VCT]},
                      "claims": [{"path": ["licenceClass"]}, {"path": ["jurisdiction"]}]})
    return {"credentials": creds}


def make_issuer(**kw) -> Oid4vciIssuer:
    return Oid4vciIssuer(MINISTRY_KEY, did_of(MINISTRY_KEY), [ENDORSEMENT, LICENCE], **kw)


def make_gate(**kw) -> Oid4vpVerifier:
    return Oid4vpVerifier([did_of(MINISTRY_KEY)], verifier_key=GATE_KEY,
                          verifier_did=did_of(GATE_KEY), **kw)
