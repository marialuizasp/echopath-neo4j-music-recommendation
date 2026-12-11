"""EchoPath: safe, read-only Neo4j Aura connection test."""

import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j.exceptions import AuthError, Neo4jError, ServiceUnavailable

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"


def test_connection():
    print("=" * 50)
    print("EchoPath | Neo4j Aura Connection Test")
    print("=" * 50)

    if not ENV_FILE.is_file():
        print("[ERROR] Missing .env file in project root.")
        return

    load_dotenv(ENV_FILE, override=True)
    uri = os.getenv("NEO4J_URI", "").strip()
    username = os.getenv("NEO4J_USERNAME", "").strip()
    password = os.getenv("NEO4J_PASSWORD", "")

    if not uri.startswith("neo4j+s://") or not username or not password:
        print("[ERROR] Check NEO4J_URI, NEO4J_USERNAME and NEO4J_PASSWORD in .env.")
        return
    if password in ("SUA_SENHA_REAL", "your_neo4j_password"):
        print("[ERROR] Replace the example password in .env.")
        return

    driver = None
    try:
        print("[INFO] Connecting securely to Neo4j Aura...")
        driver = GraphDatabase.driver(
            uri,
            auth=(username, password),
            connection_timeout=15,
        )
        driver.verify_connectivity()
        print("[OK] Connection established successfully.")

        # No database name is hard-coded: use the server's home database.
        with driver.session() as session:
            total_nodes = session.execute_read(
                lambda tx: tx.run(
                    "MATCH (n) RETURN count(n) AS total_nodes"
                ).single()["total_nodes"]
            )

        print("[OK] Read-only query executed successfully.")
        print(f"[OK] Current nodes: {total_nodes}")
        print("[SUCCESS] EchoPath is connected to Neo4j Aura!")
    except AuthError as error:
        print(f"[ERROR] Authentication failed: {error}")
    except ServiceUnavailable as error:
        print(f"[ERROR] Connection unavailable: {error}")
    except Neo4jError as error:
        print(f"[ERROR] Neo4j database error: {error}")
    except Exception as error:
        print(f"[ERROR] Unexpected {type(error).__name__}: {error}")
    finally:
        if driver is not None:
            driver.close()
            print("[INFO] Driver closed.")
        print("=" * 50)


if __name__ == "__main__":
    test_connection()
