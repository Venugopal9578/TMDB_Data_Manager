import os
import requests
import json
import logging
from dotenv import load_dotenv
from datetime import datetime

# --- SETTINGS & LOGGING ---
load_dotenv()
ROOT_DIR = r"D:\Personal\Personal_Projects\TMDB_Data_Manager"
LOG_FILE = os.path.join(ROOT_DIR, "logs", f"etl_{datetime.now().strftime('%Y%m')}.log")

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

TOKEN = os.getenv("TMDB_READ_TOKEN")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "accept": "application/json"}
BASE_URL = "https://api.themoviedb.org/3"

# --- ETL LOGIC ---
class TMDB_ETL:
    def __init__(self):
        self.today = datetime.now().strftime("%Y-%m-%d")

    def extract(self, endpoint):
        try:
            response = requests.get(f"{BASE_URL}{endpoint}", headers=HEADERS)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logging.error(f"Extraction failed for {endpoint}: {e}")
            return None

    def load(self, category, data):
        if not data: return
        folder_path = os.path.join(ROOT_DIR, "data", category)
        file_path = os.path.join(folder_path, f"data_{self.today}.json")
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
        logging.info(f"Loaded data into {category}")

    def git_push(self):
        try:
            os.chdir(ROOT_DIR)
            os.system('git add .')
            os.system(f'git commit -m "ETL Auto-Run: {self.today}"')
            os.system('git push origin main')
            logging.info("GitHub Sync Successful")
        except Exception as e:
            logging.error(f"Git Sync Failed: {e}")

    def run_pipeline(self):
        logging.info("ETL Job Started")
        
        # Define tasks: { "folder/path": "api_endpoint" }
        tasks = {
            "movies/popular": "/movie/popular",
            "movies/top_rated": "/movie/top_rated",
            "tv/popular": "/tv/popular",
            "metadata/genres": "/genre/movie/list"
        }

        for path, endpoint in tasks.items():
            data = self.extract(endpoint)
            self.load(path, data)

        self.git_push()
        logging.info("ETL Job Completed\n" + "-"*30)

if __name__ == "__main__":
    etl = TMDB_ETL()
    etl.run_pipeline()