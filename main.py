import sqlite3
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="MSP Support Desk API")

# Enables your local HTML dashboard to securely talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def init_db():
    conn = sqlite3.connect("it_support.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS servers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE, cpu INTEGER, memory INTEGER, status TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT, priority TEXT, status TEXT
        )
    """)
    # Seed initial test servers if the database is brand new
    cursor.execute("SELECT COUNT(*) FROM servers")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("INSERT INTO servers (name, cpu, memory, status) VALUES (?, ?, ?, ?)", [
            ("Naga-Core-Router", 15, 40, "Online"),
            ("Libmanan-Branch-Server", 22, 55, "Online"),
            ("Cloud-Backup-NAS", 10, 30, "Online")
        ])
    conn.commit()
    conn.close()

init_db()

class TicketCreate(BaseModel):
    description: str
    priority: str

class ServerUpdate(BaseModel):
    name: str
    cpu: int
    memory: int
    status: str

@app.get("/api/servers")
def get_servers():
    conn = sqlite3.connect("it_support.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM servers")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "cpu": r[2], "memory": r[3], "status": r[4]} for r in rows]

@app.get("/api/tickets")
def get_tickets():
    conn = sqlite3.connect("it_support.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tickets WHERE status = 'Open'")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "description": r[1], "priority": r[2], "status": r[3]} for r in rows]

@app.post("/api/tickets/{ticket_id}/resolve")
def resolve_ticket(ticket_id: int):
    conn = sqlite3.connect("it_support.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE tickets SET status = 'Resolved' WHERE id = ?", (ticket_id,))
    conn.commit()
    conn.close()
    return {"status": "Success", "message": f"Ticket {ticket_id} resolved"}

@app.post("/api/tickets/create")
def create_ticket(ticket: TicketCreate):
    conn = sqlite3.connect("it_support.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO tickets (description, priority, status) VALUES (?, ?, 'Open')", (ticket.description, ticket.priority))
    conn.commit()
    conn.close()
    return {"status": "Success"}

@app.post("/api/servers/update")
def update_server(server: ServerUpdate):
    conn = sqlite3.connect("it_support.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE servers SET cpu = ?, memory = ?, status = ? WHERE name = ?", (server.cpu, server.memory, server.status, server.name))
    conn.commit()
    conn.close()
    return {"status": "Success"}