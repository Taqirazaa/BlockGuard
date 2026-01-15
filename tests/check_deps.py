import sys
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()
sys.path.append(os.getcwd())

async def check():
    print("--- Checking Dependencies ---")
    try:
        print("Importing AgentOrchestrator...")
        from services.agent_orchestrator import AgentOrchestrator
        print("PASS: AgentOrchestrator imported.")
        
        print("Importing RagReportGenerator...")
        from services.report_generator import RagReportGenerator # Assumption: this wraps RagPipeline
        print("PASS: RagReportGenerator imported.")
        
        print("Initializing RagReportGenerator...")
        rag = RagReportGenerator()
        print("PASS: RagReportGenerator initialized.")
        
        print("Initializing AgentOrchestrator...")
        orch = AgentOrchestrator(rag_pipeline=rag.rag_pipeline)
        print("PASS: AgentOrchestrator initialized.")
        
    except Exception as e:
        print(f"FAIL: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(check())
