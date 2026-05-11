import os
import firebase_admin
from firebase_admin import credentials, firestore
from dotenv import load_dotenv


load_dotenv()

def initialize_firebase():
    """
    Initializing Firebase Client 
    """
    try:
        # Check if Firebase is already initialized
        if not firebase_admin._apps:
            cred_path = os.getenv("FIREBASE_CREDENTIALS_PATH", "serviceAccountKey.json")
            
            if not os.path.exists(cred_path):
                print(f"Error: Firebase credentials file not found at {cred_path}")
                return None

            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            print("Firebase Initialized Successfully!")
        
        # We always want to return the client, whether it was just initialized or already existed
        return firestore.client()
    
    except Exception as e:
        print(f"Firebase Initialization Error: {e}")
        return None

db = initialize_firebase()