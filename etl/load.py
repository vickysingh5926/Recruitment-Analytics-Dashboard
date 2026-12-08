import os
import json
import pandas as pd

def load_data(transformed_data, output_dir="data"):
    processed_dir = os.path.join(output_dir, "processed")
    os.makedirs(processed_dir, exist_ok=True)
    
    # Save datasets
    transformed_data["role_pipeline"].to_csv(
        os.path.join(processed_dir, "role_pipeline.csv"), index=False
    )
    transformed_data["recruiter_performance"].to_csv(
        os.path.join(processed_dir, "recruiter_performance.csv"), index=False
    )
    transformed_data["candidates_full"].to_csv(
        os.path.join(processed_dir, "candidates_full.csv"), index=False
    )
    
    # Save KPIs as JSON
    with open(os.path.join(processed_dir, "kpis.json"), "w") as f:
        json.dump(transformed_data["kpis"], f, indent=4)
        
    print(f"Loaded processed data successfully into '{processed_dir}'.")

if __name__ == "__main__":
    from etl.extract import extract_data
    from etl.transform import transform_data
    c, i, o = extract_data()
    t = transform_data(c, i, o)
    load_data(t)
