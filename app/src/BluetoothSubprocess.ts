import { spawn, type ChildProcessWithoutNullStreams } from "node:child_process";
import getPath from "./getPath.js";

export const allSubprocesses: ChildProcessWithoutNullStreams[] = [];

interface StdioMessageObject {
    messageType: string;
    messageData: string | null;
}

export class BluetoothSubprocess {
    public subprocess: ChildProcessWithoutNullStreams;

    public constructor() {
        // Get the paths to the python executable and python root folder
        const pathToPythonExecutable = getPath("bluetooth", ".venv", "bin", "python");
        const pathToPythonProjectRoot = getPath("bluetooth");

        // Create the python process that will connect with the car, via bluetooth
        const pythonSubprocess = spawn(pathToPythonExecutable, ["-m", "src.bluetooth.main"], {
            cwd: pathToPythonProjectRoot
        });

        // Store a reference to this process
        this.subprocess = pythonSubprocess;

        // Add the subprocess to the array of all subprocesses
        allSubprocesses.push(this.subprocess);

        // Subscribe to the "error" event on the subprocess
        this.subprocess.on("error", error => console.error("MAIN (ERROR):", error));        
    }

    public sendStdin(messageType: string, messageData: string | null = null) {
        // Create the stdin object to send to the bluetooth subprocess
        const stdinObject: StdioMessageObject = {
            messageType: messageType,
            messageData: messageData
        };

        console.log("[] TEST");

        // Send the message to the subprocess's stdin
        this.subprocess.stdin.write(JSON.stringify(stdinObject) + "\n");

        console.log("[][] TEST");
    }

    public waitForStdout(): Promise<StdioMessageObject> {
        return new Promise((resolve, reject) => {
            try {
                console.log("[][][] TEST");

                // Declare a variable to hold the stdout chunks from the subprocess
                let stdoutChunk = "";

                // Declare event handler for the stdout
                const handleStdout = (stdoutChunkBuffer: Buffer) => {
                    try {
                        console.log("[][][][] TEST");

                        // Attach the data from the stdout, turn it to the string, and store it in `stdoutChunk`
                        stdoutChunk += stdoutChunkBuffer.toString();

                        // Get the stdout from the first part of the chunk (the part before the first "\n"). Remove the rest of the stdout.
                        const stdout = stdoutChunk.split("\n")[0] ?? stdoutChunk;

                        // Parse the stdout
                        const stdoutObject: StdioMessageObject = JSON.parse(stdout);

                        // Stop listening for stdout
                        this.subprocess.stdout.removeListener("data", handleStdout);

                        // Resolve the promise, and return the message object
                        resolve(stdoutObject);
                    }
                    catch (error) {
                        // Stop listening for stdout
                        this.subprocess.stdout.removeListener("data", handleStdout);

                        // If an error occures, reject the promise and throw an error in the code where this function is called
                        reject(error);
                    }
                };

                // Listen for and handle the stdout
                this.subprocess.stdout.on("data", handleStdout);
            }
            catch (error) {
                // If an error occures, reject the promise and throw an error in the code where this function is called
                reject(error);
            }
        });
    }

    public async connectToCar() {
        // Send a message to the bluetooth subprocess, asking it to connect to the Arduino
        this.sendStdin("main-bluetooth--connect-to-car");

        // Wait for conformation of the subprocess's connection
        return await this.waitForStdout();
    }

    public async changeDriveState(newDriveState: string) {
        // Send a message to the bluetooth subprocess, asking it to change the drive state
        this.sendStdin("main-bluetooth--change-drive-state", newDriveState);

        // Wait for conformation of the update from the subprocess
        await this.waitForStdout();
    }
}
