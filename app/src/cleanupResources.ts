import { allSubprocesses } from "./BluetoothSubprocess.js";

function cleanupResources() {
    allSubprocesses.forEach(subprocess => {
        console.log("KILLING PYTHON PROCESS");

        subprocess.kill("SIGTERM");
    });
}

export function subscribeMainProcessToCleanupEvents() {
    process.on("exit", cleanupResources);
    process.on("SIGINT", cleanupResources);
    process.on("SIGTERM", cleanupResources);
    process.on("uncaughtException", cleanupResources);
}
