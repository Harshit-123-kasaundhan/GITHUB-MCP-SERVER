import os
import sys
from dotenv import load_dotenv

# Ensure the src directory is in the python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

# Load env
load_dotenv(os.path.join(project_root, '.env'))

from src.auth.supabase_auth import SupabaseAuth

def main():
    print("Initializing Supabase Auth...")
    try:
        auth = SupabaseAuth()
        if not auth.client:
            print("Failed to initialize client (check logs).")
            return

        print("Supabase client initialized.")
        
        if len(sys.argv) > 1:
            token = sys.argv[1]
        else:
             print("No token provided via arguments. Skipping interactive input.")
             token = ""
             
        if not token:
            print("No token provided. Skipping validation check.")
            return

        print("Verifying token...")
        try:
            user = auth.validate_token(token)
            print(f"SUCCESS! User ID: {user.id}")
            print(f"User Email: {user.email}")
        except Exception as e:
            print(f"FAILURE: Token validation failed. {e}")

    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
