import asyncio
from bleak import BleakScanner, BleakClient
from bleak.exc import BleakBluetoothNotAvailableError
from bleak.backends.service import BleakGATTService
from bleak.backends.device import BLEDevice
from .main_process_api import send_stdout_message, log_message
import sys
import json

DEVICE_NAME = "ArduinoCar"
DRIVE_SERVICE_UUID = "678630d9-bbb4-4867-af2e-fb51af7097da"

async def connect_to_car():
    log_message("Searching for car...")

    devices = await BleakScanner.discover()

    car_as_device = None

    for device in devices:
        log_message(f"Found Device: {device}")

        if device.name == DEVICE_NAME:
            car_as_device = device

            break
    else:
        send_stdout_message("bluetooth-main--car-not-found")

        return

    log_message("Connecting to car...")

    async with BleakClient(car_as_device) as car_as_client:
        drive_service = car_as_client.services.get_service(DRIVE_SERVICE_UUID)

        if drive_service == None:
            raise Exception("Car doesn't have the drive service")

        log_message(f"drive_service: {drive_service}")

        send_stdout_message("bluetooth-main--connected-to-car")

# async def find_car():
#     log_message("Searching for car...")

#     devices = await BleakScanner.discover()

#     for device in devices:
#         log_message(f"Found Device: {device}")

#         if device.name == DEVICE_NAME:
#             return device

#     # send_stdout_message("bluetooth-main--car-not-found")

#     return None

# async def connect_to_car(car: BLEDevice):
#     log_message("Connecting to car...")

#     async with BleakClient(car) as peripheral_device:
#         # send_stdout_message("bluetooth-main--connected-to-car")

#         drive_service = peripheral_device.services.get_service(DRIVE_SERVICE_UUID)

#         if drive_service == None:
#             raise Exception("Car doesn't have the drive service.")

#         log_message(f"drive_service: {drive_service}")

#         wait_for_stdin()

# def wait_for_stdin():
#     for stdin in sys.stdin:
#         if stdin:
#             # Parse the stdin
#             message_object = json.loads(stdin)

#             if message_object["messageType"] == "main-bluetooth--change-drive-state":
#                 log_message("Change the drive state!")
#             else:
#                 log_message(f"Unknown \"messageType\" ({message_object["messageType"]})")

#             log_message(f"stdin: {stdin}")
#             log_message(f"message_object: {message_object}")

async def main():
    # TODO: Move the try-catch statement to be inside of the while loop


    try:
        log_message("Bluetooth process created")

        while True:
            stdin = await asyncio.to_thread(input)

            log_message(f"stdin: {stdin}")

            if stdin:
                # Parse the stdin
                message_object = json.loads(stdin)

                log_message(f"message_object: {message_object}")

                match message_object["messageType"]:
                    case "main-bluetooth--connect-to-car":
                        await connect_to_car()
                    case "main-bluetooth--change-drive-state":
                        log_message("Change the drive state!")
                    case _:
                        log_message(f"Unknown \"messageType\" (\"{message_object["messageType"]}\")")



        # log_message("Searching for car...")

        # send_stdout_message("bluetooth-main--test-test-test")
        # send_stdout_message("bluetooth-main--connected-to-car")
        # send_stdout_message("bluetooth-main--abc")

        # log_message("TEST")








        # Keep this code:
        # log_message("Searching for car...")
        # devices = await BleakScanner.discover()

        # log_message("TEST TEST TEST")

        # target_device = None

        # for device in devices:
        #     log_message(f"Found Device: {device}")

        #     if device.name == DEVICE_NAME:
        #         target_device = device
        #         break
        # else:
        #     send_stdout_message("bluetooth-main--car-not-found")
        #     return

        # log_message("Connecting to car...")

        # async with BleakClient(target_device) as peripheral_device:
        #     send_stdout_message("bluetooth-main--connected-to-car")

        #     drive_service = peripheral_device.services.get_service(DRIVE_SERVICE_UUID)

        #     if drive_service == None:
        #         raise Exception("Car doesn't have the drive service.")

        #     log_message(f"drive_service: {drive_service}")

        #     wait_for_stdin(drive_service)

    except BleakBluetoothNotAvailableError:
        send_stdout_message("bluetooth-main--bluetooth-off")
        # log_message("Error: Bluetooth cannot be used. This device likely has it turned off.")

    except Exception as ex:
        send_stdout_message("bluetooth-main--unknown-error", str(ex))
        # log_message(f"Error: {ex}")

if __name__ == "__main__":
    asyncio.run(main())
