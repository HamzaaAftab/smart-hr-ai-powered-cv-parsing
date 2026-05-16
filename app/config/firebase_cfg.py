import os
import json
import base64
import tempfile
import firebase_admin
from firebase_admin import credentials, firestore
from dotenv import load_dotenv


load_dotenv()

def initialize_firebase():
    """
    Initializing Firebase Client.
    
    Supports two modes:
    - Production (HF Spaces): Reads FIREBASE_CREDENTIALS_B64 env var (Base64-encoded JSON)
      and writes it to a temp file for Firebase SDK to read.
    - Local Development: Reads serviceAccountKey.json file from disk
    """
    try:
        # Check if Firebase is already initialized
        if not firebase_admin._apps:
            # Mode 1: Base64-encoded credentials (for HF Spaces / Production)
            cred_b64 = os.getenv("FIREBASE_CREDENTIALS_B64")
            if cred_b64:
                # Decode Base64 and write to temp file (avoids private key escaping issues)
                decoded_bytes = base64.b64decode(cred_b64)
                tmp_cred_path = os.path.join(tempfile.gettempdir(), "firebase_creds.json")
                with open(tmp_cred_path, "wb") as f:
                    f.write(decoded_bytes)
                cred = credentials.Certificate(tmp_cred_path)
                print("Firebase: Using Base64-encoded credentials from environment.")
            else:
                # Mode 2: File-based credentials (for local development)
                cred_path = os.getenv("FIREBASE_CREDENTIALS_PATH", "serviceAccountKey.json")
                
                if not os.path.exists(cred_path):
                    print(f"Error: Firebase credentials file not found at {cred_path}")
                    return None

                cred = credentials.Certificate(cred_path)
                print("Firebase: Using credentials file from disk.")

            firebase_admin.initialize_app(cred)
            print("Firebase Initialized Successfully!")
        
        # We always want to return the client, whether it was just initialized or already existed
        return firestore.client()
    
    except Exception as e:
        print(f"Firebase Initialization Error: {e}")
        return None

db = initialize_firebase()