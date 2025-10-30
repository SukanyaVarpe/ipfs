# generate_keys.py
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization
import os

def generate_ecc_keys():
    os.makedirs("university/keys", exist_ok=True)

    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()

    with open("university/keys/private_key.pem", "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        ))

    with open("university/keys/public_key.pem", "wb") as f:
        f.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))

    print("✅ ECC keys generated successfully!")

if __name__ == "__main__":
    generate_ecc_keys()
"""
generating university ECC keys that:

must later be loaded by your blockchain and certificate scripts,

may need to be shared (the public key) for verification by employers,

and must be stored (the private key) in a standard format for cryptographic signing.

PEM makes all of this easy:

 Python code can load it directly using serialization.load_pem_private_key().

Employers can verify certificates using public_key.pem.

can reuse the same key pair across systems or tools.

generate_keys.py — step-by-step explanation (paste this in your file)

1) Import modules
   - `ec` from `cryptography.hazmat.primitives.asymmetric`:
       used to generate Elliptic Curve (ECC) keys.
   - `serialization` from `cryptography.hazmat.primitives`:
       used to convert key objects into bytes (PEM) for saving to files.
   - `os`:
       used to create directories.

2) Define function `generate_ecc_keys()`
   - Purpose: create an ECC key pair and save them to files.

3) Ensure output directory exists:
   - `os.makedirs("university/keys", exist_ok=True)`:
       creates the directory `university/keys` if it doesn't exist already.
       `exist_ok=True` prevents an error if the directory already exists.

4) Generate ECC private key:
   - `private_key = ec.generate_private_key(ec.SECP256R1())`
       creates a new private key using the SECP256R1 curve (commonly used, secure curve).

5) Derive public key from private key:
   - `public_key = private_key.public_key()`
       creates the corresponding public key (mathematically derived from the private key).

6) Serialize and save the private key:
   - Open `university/keys/private_key.pem` in binary write mode.
   - `private_key.private_bytes(...)` converts the key to PEM bytes with:
       - `encoding=PEM` (standard PEM text format)
       - `format=TraditionalOpenSSL` (widely-compatible private key format)
       - `encryption_algorithm=NoEncryption()` (saves unencrypted; change for production)
   - Write the bytes to the file and close it.

7) Serialize and save the public key:
   - Open `university/keys/public_key.pem` in binary write mode.
   - `public_key.public_bytes(...)` converts the key to PEM bytes with:
       - `encoding=PEM`
       - `format=SubjectPublicKeyInfo` (standard public key format)
   - Write the bytes to the file and close it.

8) Print confirmation:
   - `print("✅ ECC keys generated successfully!")` to let you know the files were created.




"""
