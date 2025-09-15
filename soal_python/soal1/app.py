from flask import Flask, jsonify, request
from datetime import datetime
import random, string

from function.db_helper import MySQLClient

PORT = 8080

def _nowStr():
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

def _genNodeId():
    chars = string.ascii_letters + string.digits
    return "NODE-" + "".join(random.choice(chars) for _ in range(5))

class NodeService:
    def __init__(self, db: MySQLClient):
        self.db = db

    def readAll(self):
        conn = self.db.getConnection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id, name, updated_at FROM nodeDB ORDER BY updated_at DESC")
        rows = cur.fetchall()
        cur.close()
        return rows

    def createNode(self, name: str):
        node_id = _genNodeId()
        updated_at = _nowStr()
        conn = self.db.getConnection()
        cur = conn.cursor()
        cur.execute("INSERT INTO nodeDB (id, name, updated_at) VALUES (%s, %s, %s)",
                    (node_id, name, updated_at))
        cur.close()
        return node_id, updated_at

    def updateNode(self, node_id: str, name: str):
        updated_at = _nowStr()
        conn = self.db.getConnection()
        cur = conn.cursor()
        cur.execute("UPDATE nodeDB SET name=%s, updated_at=%s WHERE id=%s",
                    (name, updated_at, node_id))
        affected = cur.rowcount
        cur.close()
        return affected, updated_at

    def deleteNode(self, node_id: str):
        conn = self.db.getConnection()
        cur = conn.cursor()
        cur.execute("DELETE FROM nodeDB WHERE id=%s", (node_id,))
        affected = cur.rowcount
        cur.close()
        return affected

def create_app():
    app = Flask(__name__)
    svc = NodeService(MySQLClient())

    @app.get("/api/read/node")
    def read_node():
        rows = svc.readAll()
        return jsonify({
            "status": True,
            "message": "OK",
            "data": rows
        }), 200

    @app.post("/api/create/node")
    def create_node():
        payload = request.get_json(force=True, silent=True) or {}
        name = payload.get("name")
        if not name:
            return jsonify({"status": False, "message": "name required"}), 400
        node_id, updated_at = svc.createNode(name)
        rows = svc.readAll()
        return jsonify({
            "status": True,
            "message": f"inserted {node_id} at {updated_at}",
            "data": rows
        }), 201

    @app.put("/api/update/node")
    def update_node():
        payload = request.get_json(force=True, silent=True) or {}
        node_id = payload.get("id")
        name = payload.get("name")
        if not node_id or not name:
            return jsonify({"status": False, "message": "id and name required"}), 400
        affected, updated_at = svc.updateNode(node_id, name)
        if affected == 0:
            return jsonify({"status": False, "message": "not found"}), 404
        rows = svc.readAll()
        return jsonify({
            "status": True,
            "message": f"updated {node_id} at {updated_at}",
            "data": rows
        }), 200

    @app.delete("/api/delete/node")
    def delete_node():
        payload = request.get_json(force=True, silent=True) or {}
        node_id = payload.get("id")
        if not node_id:
            return jsonify({"status": False, "message": "id required"}), 400
        affected = svc.deleteNode(node_id)
        if affected == 0:
            return jsonify({"status": False, "message": "not found"}), 404
        rows = svc.readAll()
        return jsonify({
            "status": True,
            "message": f"deleted {node_id}",
            "data": rows
        }), 200

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=PORT)
