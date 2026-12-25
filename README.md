# Redragon K729 PRO permanent light-bar OFF

Tool that switches off and back on the small LED bar above the arrow keys
of the **Redragon OTIIM K729WGB-RGB-PRO** (USB `VID_258A&PID_010C`). That bar
cannot be turned off from the official Redragon software, Fn shortcuts, or any
known configurator; this tool writes one byte of the keyboard's saved settings
page instead. The off state is latched in the keyboard itself: it survives
unplugging, mode-switch changes and reboots. Key backlighting, effects and
profiles are not touched.

## Warning

- Unofficial tool. Use on your own devices **at your own risk**; no warranty.
- It modifies exactly one byte of the keyboard's saved settings; `on` writes
  back the factory default, so the original state is always recoverable.
- Never send random bytes to undocumented command channels of these
  controllers (some can soft-brick the MCU, recoverable only by physical
  reflash). This tool uses only the documented read/write reports.
- `258A:010C` is a generic controller ID shared by many budget keyboards; byte
  meanings may differ between models and firmware versions. This tool is
  written for the K729WGB-RGB-PRO do not assume it works on other models.

## Requirements

- Windows (tested on Windows 11), Python 3.12+
- `pip install hidapi`
- A **data** USB-C cable (charge-only cables will not enumerate the device)
- Keyboard connected by cable while running the commands

## Usage

```bat
python -u bar_batch.py off    :: turn the light bar OFF (permanent)
python -u bar_batch.py on     :: restore the factory behaviour (bar on)
```

No parameters. The command waits up to 40 s for the keyboard to appear and
confirms the write by reading the settings page back.

## Verifying the effect

Unplug the cable and move the rear mode switch to **2.4G** the bar above the
arrows should stay dark. Re-plugging the cable makes the bar show the charging
animation again (normal firmware behaviour, independent of this setting).