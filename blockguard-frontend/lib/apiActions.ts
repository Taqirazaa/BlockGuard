// blockguard-frontend/lib/apiActions.ts

// Define the expected structure for the successful API response
interface ApiData {
    timestamp: string;
    service_status: string;
    action_key: string;
}

// Define the type for the API_ACTIONS object keys
export interface ApiActions {
    [key: string]: () => Promise<ApiData>;
}

// Helper function to simulate a delayed network call
const simulateApiCall = (success: boolean, actionName: string): Promise<ApiData> => {
    return new Promise((resolve, reject) => {
        setTimeout(() => {
            if (success) {
                // Success state data
                resolve({
                    timestamp: new Date().toISOString(),
                    service_status: 'HEALTHY',
                    action_key: actionName,
                });
            } else {
                // Error state simulation
                reject(new Error(`[${actionName} Error]: Data service connection refused. Code 503.`));
            }
        }, 1500); // 1.5 second delay
    });
};

/**
 * API_ACTIONS: The primary object containing all executable functions.
 * The keys used here become the [ACTION_KEY] in the component props.
 */
export const API_ACTIONS: ApiActions = {
    // [CARD_ID]: 'system-health-check' -> [ACTION_KEY]: 'RUN_HEALTH_CHECK'
    RUN_HEALTH_CHECK: () => simulateApiCall(true, 'RUN_HEALTH_CHECK'),

    // [CARD_ID]: 'database-sync' -> [ACTION_KEY]: 'SYNC_DATABASE'
    SYNC_DATABASE: () => simulateApiCall(false, 'SYNC_DATABASE'),
};