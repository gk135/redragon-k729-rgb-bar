"""Light-bar switch for Redragon K729 PRO (Sinowealth 258A:010C).

Usage:
  python bar_batch.py off    byte 0x1D = 0x00 -> light bar permanently off
  python bar_batch.py on     byte 0x1D = 0x01 -> factory behaviour restored

Writes a single byte of the keyboard's saved settings page over HID feature
reports (read 0x84, write 0x04; stop signature 5A A5 checked before and
after). The device may be absent while charging or right after unplugging -
the command polls for up to 40 s.
"""
import sys, time
import hid

VID, PID = 0x258A, 0x010C
BUF = 520


def log(s):
    print(f"[{time.strftime('%H:%M:%S')}] {s}", flush=True)


def cfg(cmd, param=0, req_len=0, payload=b""):
    b = bytearray(BUF + 1)
    b[0] = 0x06
    b[1] = cmd
    b[2] = param
    b[3] = 0x00
    b[4] = 0x01
    b[5] = 0x00
    b[6] = req_len & 0xFF
    b[7] = (req_len >> 8) & 0xFF
    b[8:8 + len(payload)] = payload
    return bytes(b)


def wait_device(timeout=40):
    end = time.time() + timeout
    last_err = None
    while time.time() < end:
        try:
            devs = [d for d in hid.enumerate(VID, PID)
                    if d["interface_number"] == 1 and d["usage_page"] in (0xFF00, 0xFF04)]
            if devs:
                h = hid.device()
                h.open_path(devs[min(2, len(devs) - 1)]["path"])
                return h
        except Exception as e:
            last_err = e
        time.sleep(1.0)
    sys.exit(f"TIMEOUT waiting for device {VID:04X}:{PID:04X} ({timeout}s) - "
             f"connect the keyboard with a DATA cable. {last_err or ''}")


def read_page(h):
    h.send_feature_report(cfg(0x84, req_len=0x80))
    time.sleep(0.015)
    time.sleep(0.03)
    r = h.get_feature_report(0x06, BUF + 1)
    b = bytes(bytearray(r))
    if len(b) < 8 + 128:
        return None
    return bytearray(b[8:8 + 128])


def write_page(h, page):
    h.send_feature_report(cfg(0x04, payload=bytes(page)))
    time.sleep(0.05)


def check_stop(p):
    return p is not None and p[-2:] == bytes([0x5A, 0xA5])


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else None

    if cmd in ("off", "on"):
        h = wait_device()
        p = read_page(h)
        if not check_stop(p):
            sys.exit("Invalid settings page (stop 5A A5 missing) - aborting.")
        p[0x1D] = 0x00 if cmd == "off" else 0x01
        write_page(h, p)
        chk = read_page(h)
        if not check_stop(chk) or chk[0x1D] != p[0x1D]:
            sys.exit("Write of byte 0x1D not confirmed by read-back!")
        log(f"0x1D set to {p[0x1D]:02X} "
            f"({'light bar OFF (permanent)' if cmd == 'off' else 'factory state restored'})")
        h.close()
        return

    sys.exit("Unknown command. Usage: bar_batch.py off | on")


if __name__ == "__main__":
    main()