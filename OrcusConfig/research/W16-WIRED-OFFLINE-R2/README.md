# W16 wired offline supervisor R2 (not flashable)

This is a separate revision of the pure software model, not a firmware release. The original W16 ZIP is unchanged. No real sensor, HID, SPI, or flashing operation was performed.

Three model defects were reproduced against R1: no timeout while awaiting first SOF; recovery time was anchored to zero before any SOF/poll; a skipped exposure ID (10 -> 12) was accepted as a normal cycle. R2 requires an explicit monotonic enable timestamp, bounds the initial SOF wait to one period (both poll and SOF paths), and rejects a forward frame-ID jump greater than one. The stationary rollover test now uses consecutive IDs. All 15 unittest cases pass with `python -B -m unittest -v test_wired`.

This only strengthens software acceptance and fail-safe logic. The independent hardware exposure ID, actuator, SPI ownership and bounded factory restore remain unverified for ORCUS. No sensor register or real timing value is supplied; all fixtures are synthetic. Do not flash or connect this model to a device.
