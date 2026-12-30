"""Only run AFTER the user has manually installed the specific E2 mouse updater.

No arbitrary address, HID command, configuration write, reset, firmware upload or
capture enable. --once is a single allow-listed resource GET and bounded identity
queries; all matching payload bytes are preserved, no device path or serial.
"""
import ctypes as C
import json
import secrets
import struct
import subprocess
import sys
import time
from phase_gpio_live import Device, REPORT

OP=51
MAGIC=0x00D8
SCHEMA=2
REQUEST_LENGTH=8
REPLY_LENGTH=46
TIME_MASK=0xFFFFF
FLAGS=0xC0000000


def wire_packet(nonce):
    if type(nonce) is not int or not 0 < nonce < (1<<32):
        raise ValueError("nonzero uint32 nonce required")
    q=bytearray(REPORT)
    q[4:9]=bytes((REQUEST_LENGTH,1,0x96,0,OP))
    struct.pack_into("<IH",q,9,nonce,MAGIC)
    return bytes(q)


def assess_raw(d134,d132,d130,grtc,direction,cnf,meta):
    """Necessary conditions only, not a permission or a reservation."""
    unexpected=bool(d134&~0xd or d132&~0xd or d130&~0xff or grtc&~0xe080)
    pin_ok=not bool(direction&(1<<8)) and cnf==0xc
    source_bit3=bool(d130&8)
    capture_sink_bit3=bool(d132&8)
    counter_sink_bit3=bool(d134&8)
    if unexpected:
        decision="unexpected_mask_bits_stop_review"
    elif not pin_ok:
        decision="pin_state_changed_stop_review"
    elif not grtc:
        decision="no_native_grtc_free_mask_candidate"
    elif not (source_bit3 and capture_sink_bit3):
        decision="native_gpio_grtc_route_unavailable_in_observed_software_masks"
    elif grtc==0xe080:
        decision="initial_grtc_mask_unexpected_in_active_mode_review"
    else:
        decision="candidate_only_further_ownership_and_route_proof_required"
    return dict(software_route_assessment=decision,
                gpio_pullup_input_unchanged=pin_ok,
                dppic130_bit3_present=source_bit3,
                dppic132_bit3_present=capture_sink_bit3,
                dppic134_bit3_present=counter_sink_bit3,
                native_grtc_mask_bits=[i for i in range(16) if grtc&(1<<i)],
                p0_08_native_callback_flag_raw=bool(meta&0x100),
                unknown_mask_bits_present=unexpected,
                live_channel_availability_verified=False,
                actual_permission_verified=False,
                independent_counter_route_verified=False,
                atomic_snapshot=False,frame_clock_verified=False)


def decode_reply(nonce,raw):
    if len(raw)!=REPORT or raw[0]!=0:
        raise IOError("unexpected HID report length/ID")
    if raw[5:7]!=bytes((1,0x96)):
        return None # stale different GET, never resend
    if raw[1] in (0xa2,0xa3):
        raise IOError("E2 query rejected or E2 not installed; stop, do not retry")
    if raw[1]!=0xa1:
        return None
    if raw[3]!=0 or raw[4]!=REPLY_LENGTH:
        raise IOError("wrong E2 target/length; stop")
    payload=raw[7:7+REPLY_LENGTH]
    if payload[:2]!=bytes((0,OP)) or payload[2:10]!=struct.pack("<IHH",nonce,MAGIC,SCHEMA):
        raise IOError("stale nonce, wrong op/profile, magic, or schema; stop")
    d134,d132,d130,grtc,direction,cnf,meta,lo,hi=struct.unpack_from("<IIIIIIIII",payload,10)
    if meta>0xffff or hi&FLAGS:
        raise IOError("invalid E2 metadata or GRTC flags; stop")
    return dict(nonce=nonce,raw_payload_hex=payload.hex(),dppic134_raw=d134,
                dppic132_raw=d132,dppic130_raw=d130,grtc_free_mask_raw=grtc,
                gpio_dir=direction,pin_cnf=cnf,p0_08_native_metadata_raw=meta,
                grtc_after_read=lo|((hi&TIME_MASK)<<32),grtc_high_raw=hi,
                grtc_after_is_not_edge_timestamp=True,
                assessment=assess_raw(d134,d132,d130,grtc,direction,cnf,meta))


def get_once():
    with Device() as d:
        info=d.validate()
        if not info.get("firmware_family","").startswith("ZERO beta10-compatible"):
            raise IOError("Mouse is not beta10-family; stop before the E2 query")
        nonce=secrets.randbits(32) or 1
        q=C.create_string_buffer(wire_packet(nonce),REPORT)
        start=time.monotonic()
        if not d.h.HidD_SetFeature(d.handle,q,REPORT):
            raise IOError("one-shot resource query failed; stop")
        for _ in range(4):
            time.sleep(.03)
            raw=C.create_string_buffer(REPORT)
            if not d.h.HidD_GetFeature(d.handle,raw,REPORT):
                raise IOError("resource reply read failed; stop")
            data=decode_reply(nonce,raw.raw)
            if data is not None:
                return dict(device=info,experiment="E2 resource_timed one-shot read-only",
                            observation=data,host_request_ms=round((time.monotonic()-start)*1000,2),
                            host_request_time_is_not_motion_latency=True,
                            frame_clock_verified=False)
        raise IOError("no matching E2 reply; stopped without resending")


if __name__=="__main__":
    if sys.argv[1:]==["_worker"]:
        print(json.dumps(get_once(),indent=2))
    elif sys.argv[1:]==["--once"]:
        try:
            p=subprocess.run([sys.executable,"-B",__file__,"_worker"],capture_output=True,
                             text=True,timeout=5)
            print(p.stdout,end="")
            if p.returncode:
                print(p.stderr or "resource query aborted",file=sys.stderr)
                raise SystemExit(p.returncode)
        except subprocess.TimeoutExpired:
            raise SystemExit("E2 resource query exceeded five seconds; stopped without retry.")
    else:
        raise SystemExit("Explicit one-shot only: python -B obs_e2_reader.py --once")