"""
run.py - Server Entrypoint
--------------------------
Reads PORT and HOST from environment variables (configured automatically
by cloud providers like Render), and starts Uvicorn in production mode.
"""

import os
import uvicorn

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    host = os.getenv("HOST", "0.0.0.0")
    # In production, reload should be disabled for speed and stability
    reload = os.getenv("ENV", "production").lower() == "development"

    print(f"Starting Teams AI Reply Assistant on http://{host}:{port} (reload={reload})")
    uvicorn.run("app.main:app", host=host, port=port, reload=reload)
