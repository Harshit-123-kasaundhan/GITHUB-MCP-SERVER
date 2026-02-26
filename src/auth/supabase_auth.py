import os
from supabase import create_client, Client
from src.utils.logger import logger

class SupabaseAuth:
    def __init__(self):
        """
        Initialize the Supabase client.
        Requires SUPABASE_URL and SUPABASE_KEY environment variables.
        """
        self.url: str = os.environ.get("VITE_SUPABASE_URL")
        self.key: str = os.environ.get("VITE_SUPABASE_ANON_KEY")
        self.client: Client = None

        if not self.url or not self.key:
            logger.warning("SUPABASE_URL (or VITE_SUPABASE_URL) and SUPABASE_KEY (or VITE_SUPABASE_ANON_KEY) are required.")
        else:
            try:
                self.client = create_client(self.url, self.key)
                logger.info("Supabase client initialized successfully.")
            except Exception as e:
                logger.error(f"Failed to initialize Supabase client: {e}")

    def validate_token(self, token: str) -> dict:
        """
        Validate a JWT token using Supabase Auth.
        
        Args:
            token (str): The JWT token to verify.
            
        Returns:
            dict: The user data if valid.
            
        Raises:
            ValueError: If the token is invalid or auth fails.
        """
        if not self.client:
            raise ValueError("Supabase client is not initialized. Check environment variables.")

        try:
            # Supabase Python client uses 'get_user' to verify the token sent in headers or passed directly?
            # Actually, the python client is often administrative. 
            # To verify a user's JWT from the client side, we typically use the `auth.get_user(jwt)` method 
            # if the client allows passing the jwt, or we might need to set the session.
            
            # The python `supabase` library is a wrapper around `gotrue`.
            # We can use `client.auth.get_user(token)` which validates the JWT.
            
            response = self.client.auth.get_user(token)
            
            if response and response.user:
                logger.info(f"Token validated for user: {response.user.id}")
                return response.user
            else:
                raise ValueError("Invalid token or no user found.")

        except Exception as e:
            logger.error(f"Token validation failed: {e}")
            raise ValueError(f"Token validation failed: {e}")
