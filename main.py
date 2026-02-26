import sys
import os

# Ensure the src directory is in the python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

# Debug log
debug_log = os.path.join(project_root, "debug_startup.log")

try:
    # Explicitly load .env from the project root
    from dotenv import load_dotenv
    load_dotenv(os.path.join(project_root, '.env'))

    from src.mcp.server import main
except Exception as e:
    with open(debug_log, "w") as f:
        f.write(f"Startup Error: {e}")
    sys.exit(1)


if __name__ == "__main__":
    main()
