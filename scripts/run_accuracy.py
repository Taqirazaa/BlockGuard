import pandas as pd
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import os
import sys
import argparse
import json
from datetime import datetime

def main():
    parser = argparse.ArgumentParser(description="BlockGuard Accuracy Runner")
    parser.add_argument("--dataset", type=str, default=".", help="Directory containing dataset CSVs")
    parser.add_argument("--ghost", action="store_true", help="Ghost mode (metrics only, no PDFs)")
    args = parser.parse_args()

    # Define file paths
    file_day1 = os.path.join(args.dataset, 'audit_metrics_day1.csv')
    file_day2 = os.path.join(args.dataset, 'audit_metrics_day2.csv')

    # Check if files exist
    if not os.path.exists(file_day1) or not os.path.exists(file_day2):
        print(f"❌ Error: Data files not found in {args.dataset}")
        print(f"Looking for: {file_day1} and {file_day2}")
        return

    print(f"🔄 Loading datasets from {args.dataset}...")
    
    # Load data
    try:
        df_day1 = pd.read_csv(file_day1)
        df_day2 = pd.read_csv(file_day2)
    except Exception as e:
        print(f"❌ Error loading CSV files: {e}")
        return

    # Assign ground-truth labels
    # Day 1 -> true_label = 0 (Safe)
    # Day 2 -> true_label = 1 (Malicious)
    df_day1['true_label'] = 0
    df_day2['true_label'] = 1

    # Normalize columns (tx_hash or target_address -> id)
    for df in [df_day1, df_day2]:
        if 'tx_hash' in df.columns:
            df.rename(columns={'tx_hash': 'id'}, inplace=True)
        elif 'target_address' in df.columns:
            df.rename(columns={'target_address': 'id'}, inplace=True)
        elif 'target_id' in df.columns:
            df.rename(columns={'target_id': 'id'}, inplace=True)
    
    # Combine dataframes
    df = pd.concat([df_day1, df_day2], ignore_index=True)

    # Ensure risk_score exists
    if 'risk_score' not in df.columns:
        print("❌ Error: 'risk_score' column missing from data.")
        return

    # Convert risk scores to binary predictions
    # risk_score >= 50 -> 1 (malicious)
    # risk_score < 50 -> 0 (safe)
    df['predicted_label'] = df['risk_score'].apply(lambda x: 1 if x >= 50 else 0)

    # Compute metrics
    y_true = df['true_label']
    y_pred = df['predicted_label']

    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    cm = confusion_matrix(y_true, y_pred)

    # Prepare JSON results
    metrics = {
        "timestamp": datetime.now().isoformat(),
        "dataset_path": args.dataset,
        "sample_size": {
            "total": len(df),
            "baseline_day1": len(df_day1),
            "stress_day2": len(df_day2)
        },
        "metrics": {
            "accuracy": acc,
            "precision": prec,
            "recall": rec,
            "f1_score": f1
        },
        "confusion_matrix": {
            "tn": int(cm[0][0]),
            "fp": int(cm[0][1]),
            "fn": int(cm[1][0]),
            "tp": int(cm[1][1])
        }
    }

    # Save outputs
    with open("accuracy.json", "w") as f:
        json.dump({"accuracy": acc}, f, indent=4)
    
    with open("precision_recall_f1.json", "w") as f:
        json.dump({
            "precision": prec,
            "recall": rec,
            "f1_score": f1
        }, f, indent=4)
        
    with open("metrics_day1.json", "w") as f:
         json.dump(metrics, f, indent=4)

    # Print results cleanly
    print("\n" + "="*50)
    print("🚀 BlockGuard Automated Accuracy Report")
    print("="*50)
    print(f"📂 Data Loaded: {args.dataset}")
    print(f"   - Baseline (Day 1): {len(df_day1)} samples")
    print(f"   - Stress (Day 2):   {len(df_day2)} samples")
    print(f"   - Total:            {len(df)} samples")
    print("-" * 50)
    print(f"📊 Metrics:")
    print(f"   - Accuracy:      {acc:.4f}")
    print(f"   - Precision:     {prec:.4f}")
    print(f"   - Recall:        {rec:.4f}")
    print(f"   - F1 Score:      {f1:.4f}")
    print("-" * 50)
    print("🧩 Confusion Matrix:")
    print(f"                 Predicted Safe (0)   Predicted Malicious (1)")
    print(f"Actual Safe (0)       {cm[0][0]:<20} {cm[0][1]}")
    print(f"Actual Malicious (1)  {cm[1][0]:<20} {cm[1][1]}")
    print("="*50)
    print("✅ Results saved to accuracy.json, precision_recall_f1.json, metrics_day1.json\n")

if __name__ == "__main__":
    main()
