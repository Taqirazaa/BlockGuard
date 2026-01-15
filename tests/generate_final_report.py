import os
import pandas as pd
import glob

EVAL_DIR = "evaluation"
REPORT_FILE = os.path.join(EVAL_DIR, "FINAL_REPORT.md")
UNIFIED_CSV = os.path.join(EVAL_DIR, "unified_metrics.csv")

def load_unified_data():
    if os.path.exists(UNIFIED_CSV):
        return pd.read_csv(UNIFIED_CSV)
    return pd.DataFrame()

def generate_report():
    print("Generating Final Report from Unified CSV...")
    
    df = load_unified_data()
    
    if df.empty:
        print("No data found in unified_metrics.csv")
        return

    with open(REPORT_FILE, "w") as f:
        f.write("# BlockGuard Evaluation Report\n\n")
        f.write("## 1. Executive Summary\n")
        f.write("This report summarizes the performance and accuracy of the BlockGuard system components, based on the unified evaluation metrics.\n\n")
        
        # --- LLM Benchmarking ---
        f.write("## 2. LLM Benchmarking (Gemini)\n")
        llm_df = df[df["Test_Module"] == "LLM_Benchmark"]
        if not llm_df.empty:
            # Performance
            perf_df = llm_df[llm_df["Operation"] == "Pattern_Analysis"]
            if not perf_df.empty:
                avg_duration = perf_df["Duration_ms"].mean()
                avg_throughput = perf_df["Tokens_Sec"].mean()
                f.write(f"- **Average Latency**: {avg_duration:.2f} ms\n")
                f.write(f"- **Average Throughput**: {avg_throughput:.2f} tokens/sec\n")
                f.write(f"- **Total Runs**: {len(perf_df)}\n\n")
            
            # Stability Metrics
            metrics_df = llm_df[llm_df["Operation"] == "Summary_Metric"]
            f.write("### Stability Metrics\n")
            for _, row in metrics_df.iterrows():
                f.write(f"- **{row['Metric_Name']}**: {row['Metric_Value']}%\n")
        else:
            f.write("No data available.\n")
        f.write("\n")

        # --- RAG Evaluation ---
        f.write("## 3. RAG Retrieval Evaluation\n")
        rag_df = df[df["Test_Module"] == "RAG_Eval"]
        if not rag_df.empty:
            metrics_df = rag_df[rag_df["Operation"] == "Summary_Metric"]
            f.write("| Metric | Value |\n")
            f.write("|---|---|\n")
            for _, row in metrics_df.iterrows():
                f.write(f"| {row['Metric_Name']} | {float(row['Metric_Value']):.4f} |\n")
        else:
            f.write("No data available.\n")
        f.write("\n")

        # --- Agent Accuracy ---
        f.write("## 4. Agent Accuracy & Performance\n")
        
        # Compliance
        f.write("### Compliance Checker\n")
        comp_df = df[df["Test_Module"] == "Agent_Compliance"]
        if not comp_df.empty:
            acc_row = comp_df[(comp_df["Operation"] == "Summary_Metric") & (comp_df["Metric_Name"] == "Accuracy")]
            if not acc_row.empty:
                f.write(f"- **Accuracy**: {float(acc_row.iloc[-1]['Metric_Value']):.2f}%\n")
        else:
            f.write("No data available.\n")
        f.write("\n")

        # Anomaly
        f.write("### Anomaly Detector\n")
        anom_df = df[df["Test_Module"] == "Agent_Anomaly"]
        if not anom_df.empty:
            metrics = anom_df[anom_df["Operation"] == "Summary_Metric"]
            for _, row in metrics.iterrows():
                f.write(f"- **{row['Metric_Name']}**: {float(row['Metric_Value']):.4f}\n")
        else:
            f.write("No data available.\n")
        f.write("\n")

        # Risk
        f.write("### Risk Assessor\n")
        risk_df = df[df["Test_Module"] == "Agent_Risk"]
        if not risk_df.empty:
            metrics = risk_df[risk_df["Operation"] == "Summary_Metric"]
            for _, row in metrics.iterrows():
                f.write(f"- **{row['Metric_Name']}**: {float(row['Metric_Value']):.6f}\n")
        else:
            f.write("No data available.\n")
        f.write("\n")

        # --- RPC Performance ---
        f.write("## 5. RPC Performance (Infura)\n")
        rpc_df = df[df["Test_Module"] == "RPC_Performance"]
        if not rpc_df.empty:
            metrics = rpc_df[rpc_df["Operation"] == "Summary_Metric"]
            for _, row in metrics.iterrows():
                f.write(f"- **{row['Metric_Name']}**: {float(row['Metric_Value']):.2f}\n")
        else:
            f.write("No data available.\n")
        f.write("\n")

        # --- Pipeline ---
        f.write("## 6. End-to-End Pipeline\n")
        e2e_df = df[df["Test_Module"] == "E2E_Pipeline"]
        if not e2e_df.empty:
            avg_latency = e2e_df["Duration_ms"].mean()
            success_rate = (e2e_df["Status"] == "Success").mean() * 100
            f.write(f"- **Average Latency**: {avg_latency:.2f} ms\n")
            f.write(f"- **Success Rate**: {success_rate:.2f}%\n")
        else:
            f.write("No data available.\n")
        f.write("\n")

    print(f"Report generated at {REPORT_FILE}")

if __name__ == "__main__":
    generate_report()
