
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("ERROR: Supabase credentials are missing.")
else:
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

        result = supabase.table("courses").select("id").limit(1).execute()

        print("SUPABASE CONNECTION SUCCESSFUL!")
        print("Courses table is accessible.")
        print("Connection test completed.")

    except Exception as error:
        print("SUPABASE CONNECTION FAILED!")
        print("Error:", error)
