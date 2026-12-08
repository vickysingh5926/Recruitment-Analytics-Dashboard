import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_recruitment_data(output_dir="data"):
    os.makedirs(output_dir, exist_ok=True)
    
    np.random.seed(42)
    
    # 1. Configs
    roles = [
        "Software Engineer", "Data Analyst", "Product Manager", 
        "QA Engineer", "DevOps Engineer", "Data Engineer"
    ]
    role_base_salaries = {
        "Software Engineer": 95000,
        "Data Analyst": 75000,
        "Product Manager": 110000,
        "QA Engineer": 70000,
        "DevOps Engineer": 90000,
        "Data Engineer": 92000
    }
    colleges = {
        "IIT Bombay": "Tier 1",
        "BITS Pilani": "Tier 1",
        "Delhi Technological University": "Tier 1",
        "VIT University": "Tier 2",
        "Manipal Institute of Technology": "Tier 2",
        "Thapar Institute": "Tier 2",
        "Amity University": "Tier 3",
        "LPU": "Tier 3",
        "SMR University": "Tier 3"
    }
    college_names = list(colleges.keys())
    
    recruiters = [
        {"id": 101, "name": "Sarah Jenkins"},
        {"id": 102, "name": "Michael Chang"},
        {"id": 103, "name": "Amanda Ross"},
        {"id": 104, "name": "David Kim"},
        {"id": 105, "name": "Priya Sharma"}
    ]
    
    first_names = ["Rahul", "Priya", "Amit", "Sneha", "Aditya", "Neha", "Vijay", "Anjali", "Rohan", "Tanvi", 
                   "John", "Sarah", "Emily", "Michael", "David", "Jessica", "James", "Robert", "Linda", "William"]
    last_names = ["Sharma", "Verma", "Gupta", "Mehta", "Patel", "Singh", "Joshi", "Iyer", "Rao", "Nair",
                  "Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis", "Wilson", "Taylor", "Thomas"]
    
    n_candidates = 1200
    candidate_list = []
    interview_list = []
    offer_list = []
    
    start_date = datetime(2025, 6, 1)
    
    interview_id_counter = 1
    offer_id_counter = 1
    
    for c_id in range(1, n_candidates + 1):
        fname = np.random.choice(first_names)
        lname = np.random.choice(last_names)
        name = f"{fname} {lname}"
        role = np.random.choice(roles)
        exp = int(np.random.exponential(scale=3.5)) # Exp skewed towards lower years (0-15)
        exp = min(exp, 15)
        
        college = np.random.choice(college_names, p=[0.15, 0.15, 0.15, 0.12, 0.12, 0.11, 0.08, 0.06, 0.06])
        tier = colleges[college]
        
        recruiter = np.random.choice(recruiters)
        
        days_offset = np.random.randint(0, 365)
        app_date = start_date + timedelta(days=days_offset)
        
        candidate_list.append({
            "candidate_id": c_id,
            "name": name,
            "role_applied": role,
            "application_date": app_date.strftime("%Y-%m-%d"),
            "experience_years": exp,
            "college": college,
            "college_tier": tier,
            "recruiter_id": recruiter["id"],
            "recruiter_name": recruiter["name"]
        })
        
        # Interview Process Simulation
        # Round 1: Screening (Aptitude)
        aptitude_base = 45 + (exp * 2) + (15 if tier == "Tier 1" else 5 if tier == "Tier 2" else 0)
        aptitude_score = min(int(np.random.normal(aptitude_base, 10)), 100)
        aptitude_score = max(aptitude_score, 0)
        
        screen_passed = aptitude_score >= 55
        interview_list.append({
            "interview_id": interview_id_counter,
            "candidate_id": c_id,
            "round_name": "Screening",
            "score": float(aptitude_score),
            "status": "Passed" if screen_passed else "Failed"
        })
        interview_id_counter += 1
        
        if screen_passed:
            # Round 2: Technical Interview
            tech_base = 40 + (exp * 3) + (20 if tier == "Tier 1" else 10 if tier == "Tier 2" else 0)
            tech_score = min(int(np.random.normal(tech_base, 12)), 100)
            tech_score = max(tech_score, 0)
            
            tech_passed = tech_score >= 60
            interview_list.append({
                "interview_id": interview_id_counter,
                "candidate_id": c_id,
                "round_name": "Technical Interview",
                "score": float(tech_score),
                "status": "Passed" if tech_passed else "Failed"
            })
            interview_id_counter += 1
            
            if tech_passed:
                # Round 3: HR Interview
                comm_base = 55 + (exp * 1.5) + np.random.randint(-15, 15)
                comm_score = min(int(np.random.normal(comm_base, 10)), 100)
                comm_score = max(comm_score, 0)
                
                hr_passed = comm_score >= 65
                interview_list.append({
                    "interview_id": interview_id_counter,
                    "candidate_id": c_id,
                    "round_name": "HR Interview",
                    "score": float(comm_score),
                    "status": "Passed" if hr_passed else "Failed"
                })
                interview_id_counter += 1
                
                if hr_passed:
                    salary_multiplier = 1.0 + (exp * 0.08) + (0.15 if tier == "Tier 1" else 0.05 if tier == "Tier 2" else 0.0)
                    salary = float(round(role_base_salaries[role] * salary_multiplier, -2))
                    
                    prob_accept = 0.85
                    if tier == "Tier 1" and salary < role_base_salaries[role] * 1.3:
                        prob_accept = 0.50
                    elif tier == "Tier 3":
                        prob_accept = 0.95
                        
                    offer_status = "Accepted" if np.random.rand() < prob_accept else "Rejected"
                    
                    offer_offset = np.random.randint(15, 30)
                    offer_date = app_date + timedelta(days=offer_offset)
                    
                    offer_list.append({
                        "offer_id": offer_id_counter,
                        "candidate_id": c_id,
                        "offered_salary": salary,
                        "offer_status": offer_status,
                        "offer_date": offer_date.strftime("%Y-%m-%d")
                    })
                    offer_id_counter += 1
                    
    df_candidates = pd.DataFrame(candidate_list)
    df_interviews = pd.DataFrame(interview_list)
    df_offers = pd.DataFrame(offer_list)
    
    df_candidates.to_csv(os.path.join(output_dir, "candidates.csv"), index=False)
    df_interviews.to_csv(os.path.join(output_dir, "interviews.csv"), index=False)
    df_offers.to_csv(os.path.join(output_dir, "offers.csv"), index=False)
    
    print(f"Generated {len(df_candidates)} candidates, {len(df_interviews)} interview records, and {len(df_offers)} offers.")

if __name__ == "__main__":
    generate_recruitment_data()
