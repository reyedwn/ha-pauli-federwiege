import asyncio
from bleak import BleakScanner


async def main():
    found = await BleakScanner.discover(timeout=15.0, return_adv=True)
    rows = sorted(found.values(), key=lambda t: t[1].rssi, reverse=True)
    for dev, adv in rows:
        print(f"{dev.address}  rssi={adv.rssi:4d}  name={adv.local_name or dev.name!r}")
        if adv.service_uuids:
            print(f"    services: {adv.service_uuids}")
        if adv.manufacturer_data:
            for k, v in adv.manufacturer_data.items():
                print(f"    mfr 0x{k:04x}: {v.hex()}")
        if adv.service_data:
            for k, v in adv.service_data.items():
                print(f"    svcdata {k}: {v.hex()}")


asyncio.run(main())
