"""Small data-access layer for the Tailor Shop application."""
from .database import fetch_all, fetch_one, execute

class Customer:
    @staticmethod
    def all():
        return fetch_all(
            """SELECT c.customer_id, c.name, c.phone, c.email, c.address,
                      c.created_at,
                      (SELECT COUNT(*) FROM orders o WHERE o.customer_id=c.customer_id) AS order_count
               FROM customers c ORDER BY c.customer_id DESC"""
        )

    @staticmethod
    def get(customer_id):
        return fetch_one("SELECT * FROM customers WHERE customer_id=%s", (customer_id,))

    @staticmethod
    def create(name, phone, email=None, address=None):
        return execute(
            "INSERT INTO customers (name, phone, email, address) VALUES (%s,%s,%s,%s)",
            (name, phone, email or None, address or None),
        )

    @staticmethod
    def update(customer_id, name, phone, email=None, address=None):
        execute(
            """UPDATE customers SET name=%s, phone=%s, email=%s, address=%s
               WHERE customer_id=%s""",
            (name, phone, email or None, address or None, customer_id),
        )

    @staticmethod
    def delete(customer_id):
        execute("DELETE FROM customers WHERE customer_id=%s", (customer_id,))

    @staticmethod
    def measurements(customer_id):
        return fetch_all(
            "SELECT * FROM measurements WHERE customer_id=%s ORDER BY created_at DESC",
            (customer_id,),
        )

    @staticmethod
    def add_measurement(customer_id, data):
        columns = ("chest", "waist", "shoulder", "sleeve",
                   "shirt_length", "neck", "trouser_length", "hip", "notes")
        values = [data.get(key) or None for key in columns]
        return execute(
            """INSERT INTO measurements
               (customer_id,chest,waist,shoulder,sleeve,shirt_length,neck,
                trouser_length,hip,notes)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (customer_id, *values),
        )

class Order:
    @staticmethod
    def all():
        return fetch_all(
            """SELECT o.order_id, o.order_date, o.delivery_date, o.status,
                      o.total_amount, c.name AS customer_name,
                      COALESCE((SELECT SUM(p.amount) FROM payments p
                                WHERE p.order_id=o.order_id),0) AS paid_amount
               FROM orders o JOIN customers c ON c.customer_id=o.customer_id
               ORDER BY o.order_id DESC"""
        )

    @staticmethod
    def create(customer_id, order_date, delivery_date, items, notes=""):
        conn = __import__("backend.database", fromlist=["get_connection"]).get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO orders (customer_id, order_date, delivery_date, status, notes)
                   VALUES (%s,%s,%s,'Pending',%s)""",
                (customer_id, order_date, delivery_date or None, notes or None),
            )
            order_id = cursor.lastrowid
            total = 0
            for item in items:
                qty = int(item["quantity"])
                price = float(item["price_per_dress"])
                if qty < 1 or price < 0:
                    raise ValueError("Quantity must be positive and price cannot be negative.")
                cursor.execute(
                    """INSERT INTO order_items
                       (order_id,dress_type,quantity,price_per_dress)
                       VALUES (%s,%s,%s,%s)""",
                    (order_id, item["dress_type"], qty, price),
                )
                total += qty * price
            cursor.execute("UPDATE orders SET total_amount=%s WHERE order_id=%s", (total, order_id))
            conn.commit()
            return order_id
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_status(order_id, status):
        execute("UPDATE orders SET status=%s WHERE order_id=%s", (status, order_id))

class Payment:
    @staticmethod
    def all():
        return fetch_all(
            """SELECT p.payment_id,p.order_id,p.amount,p.payment_method,p.payment_date,
                      c.name AS customer_name
               FROM payments p
               JOIN orders o ON o.order_id=p.order_id
               JOIN customers c ON c.customer_id=o.customer_id
               ORDER BY p.payment_id DESC"""
        )

    @staticmethod
    def create(order_id, amount, method, notes=""):
        return execute(
            """INSERT INTO payments (order_id,amount,payment_method,notes)
               VALUES (%s,%s,%s,%s)""",
            (order_id, amount, method, notes or None),
        )
