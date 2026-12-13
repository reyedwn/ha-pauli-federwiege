"""Read-only GATT dump of the Pauli & Co motor: lists services/characteristics,
reads readable values and listens to notifications. Never writes."""
import asyncio
import time
from bleak import BleakClient, BleakScanner

NAME = "Pauli & CO pure"
LISTEN_SECONDS = 30


def fmt(data: bytes) -> str:
    txt = "".join(chr(b) if 32 <= b < 127 else "." for b in data)
    return f"{data.hex(' ')}  |{txt}|"


async def main():
    dev = await BleakScanner.find_device_by_name(NAME, timeout=20)
    if not dev:
        print("Gerät nicht gefunden")
        return
    print("Verbinde mit", dev.address)
    async with BleakClient(dev, timeout=30) as client:
        notify_chars = []
        for svc in client.services:
            print(f"\nSERVICE {svc.uuid}  ({svc.description})")
            for ch in svc.characteristics:
                props = ",".join(ch.properties)
                print(f"  CHAR {ch.uuid}  handle={ch.handle}  [{props}]  ({ch.description})")
                if "read" in ch.properties:
                    try:
                        val = await client.read_gatt_char(ch)
                        print(f"      value: {fmt(val)}")
                    except Exception as e:
                        print(f"      read error: {e}")
                for d in ch.descriptors:
                    print(f"      DESC {d.uuid} ({d.description})")
                if "notify" in ch.properties or "indicate" in ch.properties:
                    notify_chars.append(ch)

        t0 = time.time()

        def cb(ch, data):
            print(f"[{time.time() - t0:6.2f}s] NOTIFY {ch.uuid}: {fmt(bytes(data))}", flush=True)

        for ch in notify_chars:
            try:
                await client.start_notify(ch, cb)
                print("Abonniert:", ch.uuid)
            except Exception as e:
                print("notify error", ch.uuid, e)

        print(f"\nHöre {LISTEN_SECONDS}s auf Benachrichtigungen – jetzt gern am Motor Stufe ändern/Start/Stopp drücken …", flush=True)
        await asyncio.sleep(LISTEN_SECONDS)


asyncio.run(main())
