# issue_certificate.py
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.exceptions import InvalidSignature
from PIL import Image, ImageDraw, ImageFont
import qrcode, json, os, datetime
from blockchain import Blockchain

def load_private_key():
    with open("university/keys/private_key.pem", "rb") as f:
        return serialization.load_pem_private_key(f.read(), password=None)

def load_public_key():
    with open("university/keys/public_key.pem", "rb") as f:
        return serialization.load_pem_public_key(f.read())

def sign_certificate(data):
    private_key = load_private_key()
   
    # Step 1: Convert the certificate data (Python dict) into a universal JSON string
# This ensures consistent formatting across systems
    cert_json = json.dumps(data, sort_keys=True)
# Step 2: Convert the JSON string into bytes because cryptographic functions work only on bytes, not strings
    cert_bytes = cert_json.encode()
# Step 3: Sign the certificate bytes using the ECC private key
# - SHA256() → creates a unique hash of the certificate data
# - ec.ECDSA(...) → signs that hash using the Elliptic Curve Digital Signature Algorithm (ECDSA)
    signature = private_key.sign(cert_bytes, ec.ECDSA(hashes.SHA256()))
    return signature.hex()

def verify_signature(data, signature):
    public_key = load_public_key()
    try:
        #Converts hex back to bytes (bytes.fromhex())Converts data back to JSON (exact same form as during signing)Uses same algorithm (ECDSA + SHA256) for verification
        public_key.verify(bytes.fromhex(signature), json.dumps(data, sort_keys=True).encode(), ec.ECDSA(hashes.SHA256()))

        return True
    except InvalidSignature:
        return False

def issue_certificate(name, course, university):
    os.makedirs("student_wallet", exist_ok=True)
    os.makedirs("static/qr", exist_ok=True)
    os.makedirs("static/certificates", exist_ok=True)

    cert_data = {
        "name": name,
        "course": course,
        "university": university,
        "date": str(datetime.date.today())
    }

    signature = sign_certificate(cert_data)
    cert_data["signature"] = signature

    cert_filename = f"{name.replace(' ', '_')}_{course.replace(' ', '_')}.json"
    cert_path = f"student_wallet/{cert_filename}"

    with open(cert_path, "w") as f:
        json.dump(cert_data, f, indent=4)

    # Blockchain entry
    blockchain = Blockchain()
    blockchain.add_block(cert_data)

    # QR code
    qr_img = qrcode.make(json.dumps(cert_data))
    qr_path = f"static/qr/{name}_{course}.png"
    qr_img.save(qr_path)

    # Certificate image
    img = Image.new("RGB", (800, 600), color="white")
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default()

    d.text((200, 100), f"Certificate of Completion", fill="black", font=font)
    d.text((200, 200), f"Name: {name}", fill="black", font=font)
    d.text((200, 250), f"Course: {course}", fill="black", font=font)
    d.text((200, 300), f"University: {university}", fill="black", font=font)
    d.text((200, 350), f"Date: {cert_data['date']}", fill="black", font=font)

    qr = Image.open(qr_path)
    img.paste(qr.resize((150, 150)), (600, 400))

    cert_img_path = f"static/certificates/{name}_{course}.png"
    img.save(cert_img_path)

    return cert_path, cert_img_path
