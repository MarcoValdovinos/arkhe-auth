from flask import Flask, request, jsonify
app = Flask(__name__)

@app.route('/webhook/test', methods=['POST'])
def test_webhook():
    return jsonify({"status": "success", "message": "Servidor local funcionando"}), 200

if __name__ == '__main__':
    app.run(port=5000)
