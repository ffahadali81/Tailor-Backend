from flask import Blueprint, jsonify, request
from .models import Order, Customer

orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")
VALID_STATUSES = {"Pending", "In Progress", "Completed", "Delivered", "Cancelled"}

@orders_bp.get("")
def list_orders():
    return jsonify(Order.all())

@orders_bp.post("")
def create_order():
    data = request.get_json(silent=True) or {}
    try:
        customer_id = int(data.get("customer_id"))
        order_date = data.get("order_date")
        if not order_date:
            return jsonify({"error": "Order date is required."}), 400
        if not Customer.get(customer_id):
            return jsonify({"error": "Customer not found."}), 404
        items = data.get("items") or []
        if not items:
            return jsonify({"error": "At least one order item is required."}), 400
        order_id = Order.create(
            customer_id, order_date, data.get("delivery_date"),
            items, data.get("notes", "")
        )
        return jsonify({"message": "Order created.", "order_id": order_id}), 201
    except (TypeError, ValueError, KeyError) as exc:
        return jsonify({"error": str(exc) or "Invalid order data."}), 400

@orders_bp.patch("/<int:order_id>/status")
def update_order_status(order_id):
    data = request.get_json(silent=True) or {}
    status = data.get("status")
    if status not in VALID_STATUSES:
        return jsonify({"error": "Invalid order status."}), 400
    Order.update_status(order_id, status)
    return jsonify({"message": "Order status updated."})
