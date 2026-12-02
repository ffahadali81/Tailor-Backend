from flask import Blueprint, jsonify, request
from .database import fetch_one
from .models import Payment

payments_bp = Blueprint("payments", __name__, url_prefix="/api/payments")

@payments_bp.get("")
def list_payments():
    return jsonify(Payment.all())

@payments_bp.post("")
def create_payment():
    data = request.get_json(silent=True) or {}
    try:
        order_id = int(data.get("order_id"))
        amount = float(data.get("amount"))
        method = data.get("payment_method", "Cash")
        if amount <= 0:
            return jsonify({"error": "Payment amount must be greater than zero."}), 400
        order = fetch_one("SELECT order_id,total_amount FROM orders WHERE order_id=%s", (order_id,))
        if not order:
            return jsonify({"error": "Order not found."}), 404
        paid = fetch_one(
            "SELECT COALESCE(SUM(amount),0) AS total FROM payments WHERE order_id=%s",
            (order_id,),
        )["total"]
        if float(paid) + amount > float(order["total_amount"]):
            return jsonify({"error": "Payment exceeds the remaining order balance."}), 400
        payment_id = Payment.create(order_id, amount, method, data.get("notes", ""))
        return jsonify({"message": "Payment recorded.", "payment_id": payment_id}), 201
    except (TypeError, ValueError) as exc:
        return jsonify({"error": "Please provide a valid order ID and amount."}), 400
