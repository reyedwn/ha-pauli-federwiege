"""Start the Pauli & Co motor with its current settings.

Writes ASCII "1" to the 'running' characteristic (b206b37f) – the value the
motor itself reports while running – and reads the state back. Nothing else
is written.
"""
import asyncio
import time
from bleak import BleakClient, BleakScanner

NAME = "Pauli & CO pure"
RUNNING = "b206b37f-e7ab-4e5b-abd3-ad608f84b7f6"
WATCH = {
    "running": RUNNING,
    "timer_remaining": "04eb84ff-a86d-4695-92e5-588701d83ed5",
    "timer_total": "ca1b497a-fa83-4810-be34-d217001e307f",
    "level": "600441c1-fd6a-40a8-ba02-8acd479d0fc1",
    "alert": "dd4254fd-cd9d-4a82-b16d-93934f35a6e3",
}


async def read_all(client, label):
    vals = {}
    for k, u in WATCH.items():
        vals[k] = (await client.read_gatt_char(u)).decode("ascii", "replace")
    print(f"{label}: {vals}", flush=True)
    return vals


async def main():
    dev = await BleakScanner.find_device_by_name(NAME, timeout=20)
    if not dev:
        print("Gerät nicht gefunden (noch mit Home Assistant verbunden?)")
        return
    async with BleakClient(dev, timeout=30) as client:
        before = await read_all(client, "vorher")
        if before["running"] == "1":
            print("Motor läuft bereits – nichts geschrieben.")
            return
        t0 = time.time()
        await client.start_notify(
            RUNNING,
            lambda c, d: print(f"[{time.time()-t0:5.1f}s] running -> {d.decode()}", flush=True),
        )
        await client.write_gatt_char(RUNNING, b"1", response=True)
        print("Startbefehl gesendet", flush=True)
        await asyncio.sleep(4)
        await read_all(client, "nach 4 s")
        await asyncio.sleep(6)
        await read_all(client, "nach 10 s")


asyncio.run(main())
