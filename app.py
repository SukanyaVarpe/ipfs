# app.py
from flask import Flask, render_template, request, send_file, jsonify
from issue_certificate import issue_certificate, verify_signature
from blockchain import Blockchain
import json, os

app = Flask(__name__, static_folder="static", template_folder="templates")

# 🏠 Home Page
@app.route('/')
def index():
    return render_template('index.html')


# 🎓 Issue New Certificate
@app.route('/issue', methods=['GET', 'POST'])
def issue():
    if request.method == 'POST':
        name = request.form['name']
        course = request.form['course']
        university = request.form['university']

        # Issue the certificate
        cert_json, cert_img = issue_certificate(name, course, university)

        return render_template('issue.html', success=True, cert_img=cert_img)

    return render_template('issue.html')


# 💼 Student Wallet
@app.route('/wallet')
def wallet():
    wallet_dir = "student_wallet"
    os.makedirs(wallet_dir, exist_ok=True)

    cert_files = [f for f in os.listdir(wallet_dir) if f.endswith(".json")]
    certificates = []

    for file in cert_files:
        path = os.path.join(wallet_dir, file)
        with open(path, "r") as f:
            data = json.load(f)
            certificates.append({
                "filename": file,
                "name": data.get("name", ""),
                "course": data.get("course", ""),
                "university": data.get("university", ""),
                "date": data.get("date", ""),
                "signature": data.get("signature", "")
            })

    return render_template('wallet.html', certificates=certificates)


# ✅ Verify Certificate
@app.route('/verify', methods=['GET', 'POST'])
def verify():
    if request.method == 'POST':
        if 'file' not in request.files:
            return render_template('verify.html', error="No file uploaded")

        file = request.files['file']
        if not file:
            return render_template('verify.html', error="No file selected")

        try:
            data = json.load(file)
            signature = data.pop("signature", None)

            if not signature:
                return render_template('verify.html', result=False, error="Signature missing")

            result = verify_signature(data, signature)
            return render_template('verify.html', result=result)
        except Exception as e:
            return render_template('verify.html', error=f"Invalid file: {e}")

    return render_template('verify.html')


# ⛓️ Blockchain Viewer
@app.route('/blockchain')
def blockchain_view():
    blockchain = Blockchain()
    chain_data = blockchain.get_chain()
    return render_template('blockchain.html', chain=chain_data)


# 📦 API route to get blockchain (optional)
@app.route('/api/blockchain')
def get_blockchain():
    blockchain = Blockchain()
    return jsonify(blockchain.get_chain())


if __name__ == '__main__':
    os.makedirs("student_wallet", exist_ok=True)
    os.makedirs("static/qr", exist_ok=True)
    os.makedirs("static/certificates", exist_ok=True)
    os.makedirs("blockchain_data", exist_ok=True)

    app.run(debug=True)
