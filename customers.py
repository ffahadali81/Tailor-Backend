from flask import Blueprint, jsonify, request
from .models import Customer

customers_bp = Blueprint("customers", __name__, url_prefix="/api/customers")

@customers_bp.get("")
def list_customers():
    return jsonify(Customer.all())

@customers_bp.post("")
def create_customer():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    phone = (data.get("phone") or "").strip()
    if not name or not phone:
        return jsonify({"error": "Name and phone are required."}), 400
    customer_id = Customer.create(name, phone, data.get("email"), data.get("address"))
    return jsonify({"message": "Customer created.", "customer_id": customer_id}), 201

@customers_bp.get("/<int:customer_id>")
def get_customer(customer_id):
    customer = Customer.get(customer_id)
    if not customer:
        return jsonify({"error": "Customer not found."}), 404
    customer["measurements"] = Customer.measurements(customer_id)
    return jsonify(customer)

@customers_bp.put("/<int:customer_id>")
def update_customer(customer_id):
    if not Customer.get(customer_id):
        return jsonify({"error": "Customer not found."}), 404
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    phone = (data.get("phone") or "").strip()
    if not name or not phone:
        return jsonify({"error": "Name and phone are required."}), 400
    Customer.update(customer_id, name, phone, data.get("email"), data.get("address"))
    return jsonify({"message": "Customer updated."})

@customers_bp.delete("/<int:customer_id>")
def delete_customer(customer_id):
    if not Customer.get(customer_id):
        return jsonify({"error": "Customer not found."}), 404
    Customer.delete(customer_id)
    return jsonify({"message": "Customer deleted."})

@customers_bp.post("/<int:customer_id>/measurements")
def add_measurement(customer_id):
    if not Customer.get(customer_id):
        return jsonify({"error": "Customer not found."}), 404
    data = request.get_json(silent=True) or {}
    try:
        measurement_id = Customer.add_measurement(customer_id, data)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"message": "Measurement saved.", "measurement_id": measurement_id}), 201
