import pandas as pd
import numpy as np

def transform_data(candidates, interviews, offers):
    # Convert dates to datetime objects
    candidates = candidates.copy()
    candidates["application_date"] = pd.to_datetime(candidates["application_date"])
    
    offers = offers.copy()
    offers["offer_date"] = pd.to_datetime(offers["offer_date"])
    
    # 1. Pipeline aggregation (Candidates per role)
    role_pipeline = candidates.groupby("role_applied").size().reset_index(name="applications")
    
    # 2. Offers accepted
    hired = offers[offers["offer_status"] == "Accepted"].copy()
    
    # Merge candidates with offers to compute time-to-hire
    candidate_offers = pd.merge(candidates, offers, on="candidate_id", how="left")
    candidate_hired = candidate_offers[candidate_offers["offer_status"] == "Accepted"].copy()
    
    # Time to Hire in days
    candidate_hired["time_to_hire"] = (candidate_hired["offer_date"] - candidate_hired["application_date"]).dt.days
    
    # Calculate overall KPIs
    total_apps = len(candidates)
    total_screened = interviews[interviews["round_name"] == "Screening"].shape[0]
    total_interviewed = interviews[interviews["round_name"] == "Technical Interview"].shape[0]
    total_offers = len(offers)
    total_hired = len(hired)
    
    hiring_rate = total_hired / total_apps if total_apps > 0 else 0.0
    offer_acceptance_rate = total_hired / total_offers if total_offers > 0 else 0.0
    avg_time_to_hire = candidate_hired["time_to_hire"].mean() if not candidate_hired.empty else 0.0
    
    # 3. Recruiter performance
    # Group candidates and merges
    recruiter_apps = candidates.groupby(["recruiter_id", "recruiter_name"]).size().reset_index(name="candidates_handled")
    
    # Interviews completed per recruiter (we merge candidates and interviews)
    cand_int = pd.merge(interviews, candidates, on="candidate_id", how="inner")
    recruiter_ints = cand_int.groupby(["recruiter_id", "recruiter_name"]).size().reset_index(name="interviews_conducted")
    
    # Hires closed and offers extended per recruiter
    cand_off = pd.merge(offers, candidates, on="candidate_id", how="inner")
    recruiter_offers = cand_off.groupby(["recruiter_id", "recruiter_name"]).size().reset_index(name="offers_released")
    
    recruiter_hires = cand_off[cand_off["offer_status"] == "Accepted"].groupby(["recruiter_id", "recruiter_name"]).size().reset_index(name="hires_closed")
    
    # Time-to-hire per recruiter
    recruiter_tth = candidate_hired.groupby(["recruiter_id", "recruiter_name"])["time_to_hire"].mean().reset_index(name="avg_time_to_hire")
    
    # Combine recruiter stats
    recruiter_perf = recruiter_apps.merge(recruiter_ints, on=["recruiter_id", "recruiter_name"], how="left")
    recruiter_perf = recruiter_perf.merge(recruiter_offers, on=["recruiter_id", "recruiter_name"], how="left")
    recruiter_perf = recruiter_perf.merge(recruiter_hires, on=["recruiter_id", "recruiter_name"], how="left")
    recruiter_perf = recruiter_perf.merge(recruiter_tth, on=["recruiter_id", "recruiter_name"], how="left")
    
    recruiter_perf = recruiter_perf.fillna(0)
    recruiter_perf["offer_conversion"] = recruiter_perf["hires_closed"] / recruiter_perf["offers_released"]
    recruiter_perf["offer_conversion"] = recruiter_perf["offer_conversion"].fillna(0)
    
    # 4. Composite scores for ranking
    # Pivot interviews to get round scores for each candidate
    interview_pivot = interviews.pivot(index="candidate_id", columns="round_name", values="score").reset_index()
    # Rename for convenience
    interview_pivot = interview_pivot.rename(columns={
        "Screening": "aptitude_score",
        "Technical Interview": "technical_score",
        "HR Interview": "communication_score"
    })
    # Fill NaN scores (failed candidates who didn't reach that round) with 0 or NaN
    interview_pivot = interview_pivot.fillna(0)
    
    # Merge back to candidates
    candidates_with_scores = pd.merge(candidates, interview_pivot, on="candidate_id", how="left").fillna(0)
    
    # Calculate composite score
    # final_score = technical_score*0.5 + communication_score*0.3 + aptitude_score*0.2
    candidates_with_scores["final_score"] = (
        candidates_with_scores["technical_score"] * 0.5 +
        candidates_with_scores["communication_score"] * 0.3 +
        candidates_with_scores["aptitude_score"] * 0.2
    )
    
    # Merge offer details back to candidates_with_scores
    candidates_full = pd.merge(candidates_with_scores, offers, on="candidate_id", how="left")
    failed_ids = interviews[interviews["status"] == "Failed"]["candidate_id"].unique()
    is_failed = candidates_full["candidate_id"].isin(failed_ids)
    candidates_full["offer_status"] = candidates_full["offer_status"].fillna(
        pd.Series(np.where(is_failed, "Rejected", "In Progress"), index=candidates_full.index)
    )
    
    return {
        "role_pipeline": role_pipeline,
        "recruiter_performance": recruiter_perf,
        "candidates_full": candidates_full,
        "kpis": {
            "total_applications": total_apps,
            "total_screened": total_screened,
            "total_interviewed": total_interviewed,
            "total_offers": total_offers,
            "total_hired": total_hired,
            "hiring_rate": hiring_rate,
            "offer_acceptance_rate": offer_acceptance_rate,
            "avg_time_to_hire": avg_time_to_hire
        }
    }

if __name__ == "__main__":
    from etl.extract import extract_data
    c, i, o = extract_data()
    metrics = transform_data(c, i, o)
    print("Transformation successful. Key KPI counts:")
    for k, v in metrics["kpis"].items():
        print(f"  {k}: {v}")
