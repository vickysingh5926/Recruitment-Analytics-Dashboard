import os
import pandas as pd
from etl.generator import generate_recruitment_data

def extract_data(data_dir="data"):
    candidates_path = os.path.join(data_dir, "candidates.csv")
    interviews_path = os.path.join(data_dir, "interviews.csv")
    offers_path = os.path.join(data_dir, "offers.csv")
    
    # Generate data if not present
    if not (os.path.exists(candidates_path) and os.path.exists(interviews_path) and os.path.exists(offers_path)):
        print("Data files not found. Generating mock recruitment data...")
        generate_recruitment_data(data_dir)
        
    candidates = pd.read_csv(candidates_path)
    interviews = pd.read_csv(interviews_path)
    offers = pd.read_csv(offers_path)
    
    return candidates, interviews, offers

if __name__ == "__main__":
    c, i, o = extract_data()
    print(f"Extraction successful: {len(c)} candidates, {len(i)} interviews, {len(o)} offers.")
