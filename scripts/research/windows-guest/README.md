# Windows guest test scripts (experimental)

These scripts run the Gamer Linux guest on Windows and serve unmodified Punktfunk from it. They are the tested path behind gate E in [`docs/research/gpu-substrate-checkpoint.md`](../../../docs/research/gpu-substrate-checkpoint.md). They are research tooling, not the production Windows host bootstrap.

## Folder layout on Windows

Copy the launcher, guest script and PowerShell tests into one folder. That folder must also hold the following files, which are not in the repository:

- `r31g4\rt\` is TryOmarchy's WINQ runtime r31 with Gamer's renderer DLL from the fork release `gamer-renderer-r31-g4` (patches in `docs/research/patches/winq-virglrenderer/`).
- `vm\disk.qcow2` is the Arch guest with Hyprland, Dolphin, vkSlang in `~/vkSlang`, the gate A files in `~/gateA`, and Punktfunk `348fb290` built in `~/punktfunk/target/release`.
- `vmkey` is the SSH private key for the guest user `arch`.
- `pfprobe\punktfunk-probe.exe` is Punktfunk's unmodified headless reference client, built by the fork's `gamer-pf-probe` workflow. Only the test scripts need it.

The guest needs one sudoers rule so the scripts can power it off without a password. Run this once inside the guest:

```sh
echo 'arch ALL=(root) NOPASSWD: /usr/bin/systemctl poweroff' | sudo tee /etc/sudoers.d/gamer-poweroff
sudo chmod 440 /etc/sudoers.d/gamer-poweroff
```

The test launcher selects a private VA driver only for Punktfunk. Build Mesa with [the guest patch series](../../../docs/research/patches/mesa/README.md) and install the video driver under `~/gate-csc/candidate/lib/dri` in the guest. The Windows test used Mesa 26.3.1 with 0001 and 0004, `-Dgallium-drivers=virgl -Dgallium-va=enabled -Dvideo-codecs=h264enc,h265enc -Dllvm=disabled` and `--libdir=lib`. Keep the driver and its symlinks together. Run `bash check-csc.sh` inside the guest before testing a client. The script decodes 60 color bars per codec and fails below 35 dB PSNR or on a frame count mismatch.

## Scripts

| Script | Runs on | Purpose |
|---|---|---|
| `gamer-launch.ps1` | Windows | Boots the guest, starts `guest-pfserve.sh` over SSH, and prints the address and pairing PIN. `-Stop` ends the session and powers the guest off. |
| `guest-pfserve.sh` | Guest | Serves Punktfunk, arms pairing for 10 minutes, and starts Dolphin with vkSlang for each client session. |
| `soak.ps1` | Windows | Runs one long 720p60 stream and two reconnects with `punktfunk-probe.exe`. After shutdown, FFmpeg on `PATH` samples every 30th decoded frame to reject all-zero luma. This does not verify the scene or performance. |
| `hzrun.ps1` | Windows | Runs one probe stream (default HEVC 2400x1504 at 165 Hz) and starts `vkcube` in the guest, so the screen changes every refresh. Prints QEMU's CPU and GPU-engine use, Punktfunk's `src_fps` and encode-chain times, and the probe's latency split. |
| `encbase.ps1` | Windows | Native encoder baseline: runs `encode_latency_probe.exe` (fork release `gamer-probe-13`) with AMF and Media Foundation, paced and unpaced, at one or two frames in flight, and samples its GPU engine use. |
| `image-boot.ps1` | Windows | Boots the Gamer guest image from `runtime/image` (files from a `gamer-image-draft-<n>` prerelease, in `-ImageDir`) with direct kernel boot and a throwaway disk overlay, and waits for root SSH on port 2224. |
| `image-stream.ps1` | Windows | For a guest booted with `image-boot.ps1`: pairs the probe, runs one probe stream (default HEVC 2400x1504 at 165 Hz) with `vkcube` as content, and prints the same figures as `hzrun.ps1`. |
| `stoptest.ps1` | Windows | Checks that `gamer-launch.ps1 -Stop` ends an active stream and QEMU exits. |

## Use

1. Run `powershell -File gamer-launch.ps1` on the Windows PC. A QEMU window opens. Windows may ask once to allow QEMU through the firewall.
2. The launcher prints a line such as `add host 192.168.7.248:9777 and pair with PIN 8688`. The address is the PC's wired IPv4 address, and the PIN is valid for 10 minutes.
3. In a Punktfunk client on another machine, add that host by address and pair with the PIN. Discovery does not cross QEMU's user-mode network, so the host must be added by hand.
4. Dolphin starts with the vkSlang scanline shader when the client connects. The test suite uses a 320×240 logical shader input, matching the Mac test. This is not the stream resolution. Verify the picture and controls. The original probe reported no mismatches even when the entire stream was green.
5. When finished, close the client and run `powershell -File gamer-launch.ps1 -Stop`.

## Known limitations

- Only UDP port 9777 is forwarded. Use the native Punktfunk client for this test.
- The original 52–56 fps measurements were made on green output. They do not establish usable performance. Compare a valid stream against native Windows.
- Dolphin does not exit on SIGTERM within 5 seconds, so `guest-pfserve.sh` kills it with SIGKILL at the end of each session.
