from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')

def load_customer_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

@app.route('/api/customers', methods=['GET'])
def get_customers():
    customers = load_customer_data()
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))

    start = (page - 1) * limit
    end = start + limit
    paginated_customers = customers[start:end]

    return jsonify({
        "data": paginated_customers,
        "total": len(customers),
        "page": page,
        "limit": limit
    })

@app.route('/api/customers/<string:customer_id>', methods=['GET'])
def get_customer(customer_id):
    customers = load_customer_data()
    customer = next((c for c in customers if c['customer_id'] == customer_id), None)
    if customer:
        return jsonify(customer)
    return jsonify({"message": "Customer not found"}), 404

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
