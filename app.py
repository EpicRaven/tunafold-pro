from fastapi import FastAPI, HTTPException, WebSocket, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
from psycopg2.extras import RealDictCursor
import json
import os
from datetime import datetime
from contextlib import contextmanager
import subprocess

app = FastAPI(title="TunaFold Pro")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

INSTANCES_FILE = "instances.json"
LOGS_DIR = "logs"
os.makedirs(LOGS_DIR, exist_ok=True)

def load_instances():
    if os.path.exists(INSTANCES_FILE):
        with open(INSTANCES_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_instances(instances):
    with open(INSTANCES_FILE, 'w') as f:
        json.dump(instances, f, indent=2)

@app.get("/api/instances")
def get_instances():
    return load_instances()

@app.post("/api/instances")
def create_instance(data: dict):
    instances = load_instances()
    instance_id = data.get("name", f"pg_{len(instances)}")
    instances[instance_id] = {
        "name": data.get("name"),
        "host": data.get("host", "localhost"),
        "port": data.get("port", 5432),
        "user": data.get("user", "postgres"),
        "password": data.get("password"),
        "created_at": datetime.now().isoformat()
    }
    save_instances(instances)
    return instances[instance_id]

@app.get("/api/instances/{instance_id}/status")
def get_instance_status(instance_id: str):
    instances = load_instances()
    if instance_id not in instances:
        raise HTTPException(status_code=404, detail="Instance not found")
    
    instance = instances[instance_id]
    try:
        conn = psycopg2.connect(
            host=instance["host"],
            port=instance["port"],
            user=instance["user"],
            password=instance["password"],
            database="postgres"
        )
        conn.close()
        return {"status": "running", "instance": instance}
    except:
        return {"status": "offline", "instance": instance}

@contextmanager
def get_connection(instance_id: str, database: str = "postgres"):
    instances = load_instances()
    instance = instances.get(instance_id)
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")
    
    try:
        conn = psycopg2.connect(
            host=instance["host"],
            port=instance["port"],
            user=instance["user"],
            password=instance["password"],
            database=database
        )
        yield conn
        conn.close()
    except psycopg2.Error as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/instances/{instance_id}/databases")
def get_databases(instance_id: str):
    with get_connection(instance_id) as conn:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT datname as name FROM pg_database WHERE datistemplate = false ORDER BY datname")
        return cur.fetchall()

@app.get("/api/instances/{instance_id}/{database}/tables")
def get_tables(instance_id: str, database: str):
    with get_connection(instance_id, database) as conn:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name")
        return cur.fetchall()

@app.get("/api/instances/{instance_id}/{database}/{table}/schema")
def get_table_schema(instance_id: str, database: str, table: str):
    with get_connection(instance_id, database) as conn:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(f"SELECT column_name, data_type, is_nullable FROM information_schema.columns WHERE table_name = '{table}' AND table_schema = 'public'")
        columns = cur.fetchall()
        cur.execute(f"SELECT indexname, indexdef FROM pg_indexes WHERE tablename = '{table}'")
        indexes = cur.fetchall()
        return {"columns": columns, "indexes": indexes}

@app.post("/api/instances/{instance_id}/{database}/query")
def execute_query(instance_id: str, database: str, data: dict):
    query = data.get("query", "")
    if not query:
        raise HTTPException(status_code=400, detail="Query is required")
    
    with get_connection(instance_id, database) as conn:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cur.execute(query)
            if cur.description:
                results = cur.fetchall()
                return {"success": True, "data": results}
            else:
                conn.commit()
                return {"success": True, "affected_rows": cur.rowcount}
        except psycopg2.Error as e:
            return {"success": False, "error": str(e)}

@app.get("/api/")
def root():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8800)
