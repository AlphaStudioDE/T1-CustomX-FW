"""CustomX LS1 integration example. Hardware modes only query identity and status."""
import argparse
from contextlib import contextmanager
import ipaddress
from pathlib import Path
import struct
import subprocess
import tempfile
import time
from urllib.request import Request, urlopen
import zlib


def expect(reply, prefix):
    fields = reply.split()
    head = prefix.split()
    if fields[:len(head)] != head:
        raise ValueError(f"Expected {prefix!r}, received {reply!r}")
    return fields[len(head):]


def identify(send):
    version, name, control = expect(send("LS1 HELLO"), "LS1 OK HELLO")
    if (version, name) != ("1", "CustomX") or control not in ("0", "1"):
        raise ValueError("Unrecognized controller")
    features = expect(send("LS1 FEATURES"), "LS1 OK FEATURES")
    status = expect(send("LS1 STATUS LIVE"), "LS1 OK STATUS")
    state, done, total, in_flight, encoded = status[:5]
    job = None if encoded == "-" else bytes.fromhex(encoded).decode("ascii")
    print(f"{name} LS{version}, features: {' '.join(features)}")
    print(f"{state}, {int(done)}/{int(total)} blocks, in flight={in_flight}, job={job}")
    return features


def encode_record(x_um, y_um, feed, power, dynamic=False):
    if not (0 <= power <= 1000 and feed > 0):
        raise ValueError("Invalid power or feed")
    return struct.pack("<iiIH", x_um, y_um, feed, power | (0x8000 if dynamic else 0))


def stage(send, job, records):
    payload = b"".join(records)
    checksum = f"{zlib.crc32(payload):08X}"
    ack = expect(send(f"LS1 BEGIN {job} {len(records)} {checksum}"), "LS1 OK BEGIN")
    index = int(ack[0])
    if not 0 <= index <= len(records):
        raise ValueError("Invalid resume index")
    while index < len(records):
        chunk = records[index:index + 6]
        ack = expect(send(f"LS1 BATCH {index} {b''.join(chunk).hex()}"), "LS1 OK BATCH")
        index += len(chunk)
        if ack != [str(index)]:
            raise ValueError("Unexpected batch acknowledgement")
    expect(send("LS1 COMMIT"), "LS1 OK COMMIT")
    expect(send(f"LS1 VERIFY {job} {checksum}"), "LS1 OK VERIFY")


def simulate(executable):
    with tempfile.TemporaryDirectory() as store, subprocess.Popen(
        [str(Path(executable).resolve()), store, "--simulate"], stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, text=True, encoding="ascii",
    ) as proc:
        def send(command):
            proc.stdin.write(command + "\n")
            proc.stdin.flush()
            reply = proc.stdout.readline().strip()
            if not reply:
                raise RuntimeError("Simulator disconnected")
            print(">", command, "\n<", reply)
            return reply

        try:
            features = identify(send)
            if not {"BATCH6", "STORAGE", "CONTROL"} <= set(features):
                raise ValueError("Simulator capability mismatch")
            job = "demo-1"
            records = [encode_record(i * 1000, 1000, 600, 0) for i in range(1, 10)]
            stage(send, job, records)
            for verb in ("START", "PAUSE", "RESUME"):
                expect(send(f"LS1 {verb} {job}"), "LS1 OK " + verb)
                if verb == "PAUSE":
                    expect(send("SIM ADVANCE 1"), "SIM OK ADVANCE")
                    if expect(send("LS1 STATUS LIVE"), "LS1 OK STATUS")[0] != "paused":
                        raise RuntimeError("Pause not confirmed")
            expect(send("SIM ADVANCE 100000"), "SIM OK ADVANCE")
            if expect(send("LS1 STATUS LIVE"), "LS1 OK STATUS")[:3] != ["complete", "9", "9"]:
                raise RuntimeError("Unexpected completion state")
            expect(send(f"LS1 CLEAR JOB {job}"), "LS1 OK CLEAR")
        finally:
            proc.stdin.close()


@contextmanager
def usb_session(port):
    import serial  # optional: python -m pip install pyserial
    with serial.Serial(port=None, baudrate=115200, timeout=0.25, write_timeout=2) as link:
        link.dtr = link.rts = False
        link.port = port
        link.open()
        def send(command):
            link.write((command + "\n").encode("ascii"))
            deadline = time.monotonic() + 3
            buf = bytearray()
            while time.monotonic() < deadline:
                b = link.read(1)
                if b == b"\n":
                    line = buf.decode("ascii", errors="replace").strip()
                    buf.clear()
                    if line.startswith(("LS1 OK ", "LS1 ERR ")):
                        return line
                elif b:
                    buf.extend(b)
                    if len(buf) > 4096:
                        raise ValueError("Oversized USB response")
            raise TimeoutError("No matching LS1 reply")
        yield send


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sim", metavar="SIMULATOR_EXE")
    mode.add_argument("--usb", metavar="PORT")
    mode.add_argument("--wifi", metavar="DEVICE_IPV4")
    args = parser.parse_args()
    if args.sim:
        simulate(args.sim)
    elif args.usb:
        with usb_session(args.usb) as request:
            identify(request)
    else:
        address = ipaddress.IPv4Address(args.wifi)
        def request(command):
            req = Request(f"http://{address}/device/command", data=command.encode("ascii"),
                          headers={"X-CustomX-Action": "device"})
            with urlopen(req, timeout=4) as response:
                return response.read(4096).decode("ascii").strip()
        identify(request)
