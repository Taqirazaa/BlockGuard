"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ShieldCheck, LayoutDashboard, FileText, Settings, Wallet } from "lucide-react";
import { Button } from "@/components/ui/button";
import { apiService } from "@/services/api";
import { walletService } from "@/services/wallet";
import toast from "react-hot-toast";

export default function Navbar() {
  const [online, setOnline] = useState<boolean | null>(null);
  const [walletAddress, setWalletAddress] = useState<string | null>(null);
  const [connecting, setConnecting] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        await apiService.getHealth();
        setOnline(true);
      } catch {
        setOnline(false);
      }
    };

    checkHealth();

    const interval = setInterval(() => {
      if (!document.hidden) checkHealth();
    }, 10000);

    return () => clearInterval(interval);
  }, []);

  // Set mounted state to true after component mounts
  useEffect(() => {
    setMounted(true);
  }, []);

  // Check if wallet is already connected on mount
  useEffect(() => {
    if (!mounted) return;

    const checkWalletConnection = async () => {
      const accounts = await walletService.getAccounts();
      if (accounts.length > 0) {
        setWalletAddress(accounts[0]);
      }
    };

    checkWalletConnection();

    // Listen for account changes
    walletService.onAccountsChanged((accounts) => {
      if (accounts.length > 0) {
        setWalletAddress(accounts[0]);
        toast.success('Wallet account changed');
      } else {
        setWalletAddress(null);
        toast('Wallet disconnected');
      }
    });

    // Listen for chain changes
    walletService.onChainChanged(() => {
      window.location.reload();
    });
  }, [mounted]);

  const handleConnectWallet = async () => {
    if (!walletService.isMetaMaskInstalled()) {
      toast.error('MetaMask is not installed. Please install MetaMask extension.');
      window.open('https://metamask.io/download/', '_blank');
      return;
    }

    setConnecting(true);
    try {
      const address = await walletService.connectWallet();
      if (address) {
        setWalletAddress(address);
        toast.success('Wallet connected successfully!');
      }
    } catch (error: any) {
      toast.error(error.message || 'Failed to connect wallet');
    } finally {
      setConnecting(false);
    }
  };

  const handleDisconnect = () => {
    walletService.disconnect();
    setWalletAddress(null);
    toast('Wallet disconnected');
  };

  const getStatusColor = () => {
    if (online === null) return "bg-yellow-500 animate-pulse";
    return online ? "bg-green-500" : "bg-red-500";
  };

  const getStatusTitle = () => {
    if (online === null) return "Checking backend...";
    return online ? "Backend Online" : "Backend Offline";
  };

  return (
    <nav className="fixed top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container flex h-16 items-center justify-between px-4 mx-auto max-w-7xl">
        {/* Left: Logo + Status */}
        <div className="flex items-center gap-3 text-xl font-bold text-blue-900 dark:text-blue-200">
          <ShieldCheck size={28} className="text-blue-700 dark:text-blue-400" />
          <span className="tracking-tight">BlockGuard</span>
          <span
            className={`w-3 h-3 rounded-full ${getStatusColor()}`}
            title={getStatusTitle()}
            aria-label={getStatusTitle()}
          ></span>
        </div>

        {/* Right: Nav Buttons + Wallet */}
        <div className="flex items-center space-x-1 md:space-x-2">
          <Link href="/dashboard">
            <Button
              variant="ghost"
              className="flex items-center gap-1 font-medium text-base"
              aria-label="Go to Dashboard"
            >
              <LayoutDashboard className="h-5 w-5" />
              <span className="hidden sm:inline">Dashboard</span>
            </Button>
          </Link>

          <Link href="/reports">
            <Button
              variant="ghost"
              className="flex items-center gap-1 font-medium text-base"
              aria-label="Go to Reports"
            >
              <FileText className="h-5 w-5" />
              <span className="hidden sm:inline">Reports</span>
            </Button>
          </Link>

          <Link href="/settings">
            <Button
              variant="ghost"
              className="flex items-center gap-1 font-medium text-base"
              aria-label="Go to Settings"
            >
              <Settings className="h-5 w-5" />
              <span className="hidden sm:inline">Settings</span>
            </Button>
          </Link>

          {/* Wallet Connection */}
          <div className="ml-2 pl-2 border-l">
            {walletAddress ? (
              <div className="flex items-center gap-2">
                <div className="flex items-center gap-2 bg-green-50 dark:bg-green-900/30 px-3 py-1.5 rounded-md">
                  <div className="w-2 h-2 rounded-full bg-green-500"></div>
                  <span className="text-sm font-medium text-green-700 dark:text-green-300">
                    {walletService.formatAddress(walletAddress)}
                  </span>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleDisconnect}
                  className="text-xs"
                >
                  Disconnect
                </Button>
              </div>
            ) : (
              <Button
                onClick={handleConnectWallet}
                disabled={connecting}
                className="flex items-center gap-2"
                size="sm"
              >
                <Wallet className="h-4 w-4" />
                {connecting ? 'Connecting...' : 'Connect Wallet'}
              </Button>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
