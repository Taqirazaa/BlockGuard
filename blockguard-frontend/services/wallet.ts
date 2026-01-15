// Wallet service for MetaMask integration
export const walletService = {
    /**
     * Check if MetaMask is installed
     */
    isMetaMaskInstalled(): boolean {
        return typeof window !== 'undefined' && typeof window.ethereum !== 'undefined';
    },

    /**
     * Connect to MetaMask wallet
     * @returns Connected wallet address or null
     */
    async connectWallet(): Promise<string | null> {
        if (!this.isMetaMaskInstalled()) {
            throw new Error('MetaMask is not installed. Please install MetaMask extension.');
        }

        try {
            const accounts = await window.ethereum.request({
                method: 'eth_requestAccounts',
            });

            if (accounts && accounts.length > 0) {
                return accounts[0];
            }
            return null;
        } catch (error: any) {
            if (error.code === 4001) {
                // User rejected the connection
                throw new Error('Connection rejected by user');
            }
            throw new Error(`Failed to connect wallet: ${error.message}`);
        }
    },

    /**
     * Get current connected accounts
     */
    async getAccounts(): Promise<string[]> {
        if (!this.isMetaMaskInstalled()) {
            return [];
        }

        try {
            const accounts = await window.ethereum.request({
                method: 'eth_accounts',
            });
            return accounts || [];
        } catch (error) {
            console.error('Failed to get accounts:', error);
            return [];
        }
    },

    /**
     * Disconnect wallet (clear local state)
     */
    disconnect(): void {
        // MetaMask doesn't have a programmatic disconnect
        // This is just to clear local state
        if (typeof window !== 'undefined') {
            window.localStorage.removeItem('walletConnected');
        }
    },

    /**
     * Format wallet address for display
     */
    formatAddress(address: string): string {
        if (!address) return '';
        return `${address.substring(0, 6)}...${address.substring(address.length - 4)}`;
    },

    /**
     * Listen for account changes
     */
    onAccountsChanged(callback: (accounts: string[]) => void): void {
        if (!this.isMetaMaskInstalled()) return;

        window.ethereum.on('accountsChanged', callback);
    },

    /**
     * Listen for chain changes
     */
    onChainChanged(callback: (chainId: string) => void): void {
        if (!this.isMetaMaskInstalled()) return;

        window.ethereum.on('chainChanged', callback);
    },
};

// Extend Window interface for TypeScript
declare global {
    interface Window {
        ethereum?: any;
    }
}
