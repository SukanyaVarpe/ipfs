import json
import ipfshttpclient
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.exceptions import InvalidSignature
from blockchain import Blockchain


# Load the ECC public key for signature verification
def load_public_key():
    with open("university/keys/public_key.pem", "rb") as f:
        #to read it in usable format.
        return serialization.load_pem_public_key(f.read())

#To retrieve the original certificate data that was uploaded to IPFS during certificate issuance.
#  Fetch data stored in IPFS
def fetch_from_ipfs(ipfs_hash):
    try:
        client = ipfshttpclient.connect('/ip4/127.0.0.1/tcp/5001')
        #fetches the raw binary data of the file stored on IPFS using its hash.
        data = client.cat(ipfs_hash)
        print(" Fetched data from IPFS successfully")
        return json.loads(data.decode())
    except Exception as e:
        print(f" Failed to fetch from IPFS: {e}")
        return None


#  Verify the certificate using blockchain + IPFS + ECC signature
def verify_certificate(ipfs_hash):
    blockchain = Blockchain()
    cert_data = fetch_from_ipfs(ipfs_hash)

    if not cert_data:
        return {"status": "error", "message": "Could not fetch certificate data from IPFS"}

    # Extract the stored signature and remove it before hashing
    signature_hex = cert_data.get("signature")
    if not signature_hex:
        return {"status": "error", "message": "Signature not found in certificate data"}

    signature = bytes.fromhex(signature_hex)
    cert_copy = cert_data.copy()
    cert_copy.pop("signature", None)

    # When verifying, the data format must be exactly identical to what was signed originally.
    cert_json = json.dumps(cert_copy, sort_keys=True).encode()

    # Step 1️ ECC signature verification
    public_key = load_public_key()
    try:
        public_key.verify(signature, cert_json, ec.ECDSA(hashes.SHA256()))
        signature_valid = True
    except InvalidSignature:
        signature_valid = False

    # Step 2️ Compare hash with blockchain record
    stored_block = next((b for b in blockchain.chain if b['data'].get('ipfs_hash') == ipfs_hash), None)
    if not stored_block:
        return {"status": "error", "message": "Certificate hash not found on blockchain"}

    # Step  Final authenticity check
    if signature_valid:
        print(" Certificate is authentic")
        return {"status": "success", "message": "Certificate is authentic"}
    else:
        print(" Certificate is fake or altered")
        return {"status": "error", "message": "Certificate is fake or altered"}
