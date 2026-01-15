"use client";

import { useState, useEffect } from "react";
import Navbar from "../components/Navbar";
import { ContractUpload } from "../components/ContractUpload";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { BadgeCheck, Bug, AlertTriangle } from "lucide-react";
import toast, { Toaster } from "react-hot-toast";
import { API_ACTIONS } from "@/services/apiHandlers";
import { cn } from "@/lib/utils";

// Define specific keys used in cards to avoid full API_ACTIONS requirement
type CardId = "compliance" | "anomaly" | "risk";

const CARDS: { id: CardId; label: string; icon: any; subtitle: string }[] = [
  {
    id: "compliance",
    label: "Run Compliance Check",
    icon: BadgeCheck,
    subtitle: "Ensure adherence to regulatory standards.",
  },
  {
    id: "anomaly",
    label: "Detect Anomalies",
    icon: Bug,
    subtitle: "Identify suspicious or irregular contract activity.",
  },
  {
    id: "risk",
    label: "Assess Risk",
    icon: AlertTriangle,
    subtitle: "Analyze contract risk factors using AI agents.",
  },
];

export default function Page() {
  const [state, setState] = useState<
    Record<CardId, { loading: boolean; data?: any; error?: string }>
  >({
    compliance: { loading: false },
    anomaly: { loading: false },
    risk: { loading: false },
  });

  const [contractAddress, setContractAddress] = useState("");
  const [contractSource, setContractSource] = useState("");
  const [uploadId, setUploadId] = useState<string | null>(null);

  // Note: We leave cleanup to onClear/explicit action or user navigation for now.
  // Ideally, use a cleanup hook or API call when component unmounts if strictly required.

  const handleCard = async (id: CardId) => {
    const card = CARDS.find((c) => c.id === id);
    if (!card) return;

    // Set loading state
    setState((s) => ({
      ...s,
      [id]: { ...s[id], loading: true, error: undefined, data: undefined },
    }));
    toast.remove();

    try {
      // Pass all inputs: address, source, and uploadId
      // @ts-ignore - Dynamic dispatch
      const result = await API_ACTIONS[id](contractAddress, contractSource, uploadId);

      setState((s) => ({
        ...s,
        [id]: { ...s[id], loading: false, data: result.data ?? result },
      }));
      toast.success(`${card.label} completed successfully!`);
    } catch (error: any) {
      const errMsg = error.response?.data?.message || error.message || "Request failed";
      setState((s) => ({
        ...s,
        [id]: { ...s[id], loading: false, error: errMsg },
      }));
      toast.error(errMsg);
    }
  };

  return (
    <div>
      <Navbar />
      <Toaster position="top-right" />
      <section className="flex flex-col items-center justify-center min-h-[28vh] py-16 px-2 text-center">
        <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight mb-3 bg-gradient-to-r from-blue-600 via-slate-600 to-blue-800 dark:from-blue-200 dark:via-blue-800 dark:to-slate-300 text-transparent bg-clip-text">
          Agentic AI Auditing Dashboard
        </h1>
        <p className="max-w-xl text-slate-700 dark:text-slate-300 text-lg mb-2">
          Real-time blockchain auditing powered by intelligent agents. Secure, analyze, and assess your smart contracts with a click.
        </p>
      </section>
      <main className="flex flex-col items-center py-8">

        <div className="w-full max-w-xl mb-8 px-4">
          <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
            Smart Contract Address (Optional)
          </label>
          <input
            type="text"
            placeholder="0x..."
            value={contractAddress}
            onChange={(e) => setContractAddress(e.target.value)}
            className="w-full p-3 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 focus:ring-2 focus:ring-blue-500 outline-none transition-all mb-4"
          />

          <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
            Upload Contract File (Priority)
          </label>
          <ContractUpload
            onUploadComplete={(id) => setUploadId(id)}
            onUploadContent={(content) => setContractSource(content)}
            onClear={() => {
              setUploadId(null);
              // Optional: setContractSource("") if you want to clear source when file is removed
            }}
          />

          <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
            Contract Source Code (Fallback)
          </label>
          <textarea
            placeholder="// Paste Solidity code here if not uploading..."
            value={contractSource}
            onChange={(e) => setContractSource(e.target.value)}
            disabled={!!uploadId}
            className={cn(
              "w-full p-3 h-32 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 focus:ring-2 focus:ring-blue-500 outline-none transition-all font-mono text-sm",
              uploadId && "opacity-50 cursor-not-allowed bg-slate-100 dark:bg-slate-800"
            )}
          />

          <p className="text-xs text-slate-500 mt-1">
            Enter an address, upload a file, OR paste source code.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 w-full max-w-5xl">
          {CARDS.map((card) => {
            const Icon = card.icon;
            const cardState = state[card.id];
            return (
              <Card key={card.id} className="shadow-xl border-slate-200 dark:border-slate-800">
                <CardHeader className="flex flex-col items-center">
                  <Icon className="h-10 w-10 mb-2 text-blue-700 dark:text-blue-200" />
                  <CardTitle className="text-lg font-bold tracking-tight text-blue-800 dark:text-blue-100">
                    {card.label}
                  </CardTitle>
                  <CardDescription className="text-slate-600 dark:text-slate-400">
                    {card.subtitle}
                  </CardDescription>
                </CardHeader>
                <CardContent className="flex flex-col items-center pb-8">
                  <Button
                    className="w-full mt-4"
                    onClick={() => handleCard(card.id)}
                    disabled={cardState.loading}
                  >
                    {cardState.loading ? (
                      <span>
                        <span className="animate-spin ease-linear rounded-full h-4 w-4 border-2 border-t-blue-500 border-gray-200 inline-block align-middle mr-2"></span>
                        Running...
                      </span>
                    ) : (
                      `Run`
                    )}
                  </Button>

                  {cardState.data && (
                    <div className="mt-3 text-green-700 dark:text-green-300 text-sm font-medium w-full px-2 py-1 bg-green-50 dark:bg-green-900 rounded shadow-inner text-center whitespace-pre-wrap">
                      {typeof cardState.data === "object"
                        ? JSON.stringify(cardState.data, null, 2)
                        : String(cardState.data)}
                    </div>
                  )}

                  {cardState.error && (
                    <div className="mt-3 text-red-700 dark:text-red-300 text-sm font-medium w-full px-2 py-1 bg-red-50 dark:bg-red-900 rounded shadow-inner text-center">
                      {cardState.error}
                    </div>
                  )}
                </CardContent>
              </Card>
            );
          })}
        </div>
      </main>
    </div>
  );
}
