# Test-only patches

The patches in this folder were used during testing and must never go into a Gamer image or production build. They are kept as a record of what ran in a test.

`mesa-virgl-video-feedback-retry-and-trace.patch` is a Mesa virgl change for the Mac guest. Encoded frames sometimes came back empty, because the guest read the encode feedback before the host had written it. The patch's `VIRGL_FB_RETRY=1` switch re-reads the feedback until it is ready, which hid the problem during the Mac streaming test. The patch also contains trace and experiment switches. The real fix belongs in OmacVM's virglrenderer on the host, carried as Gamer's own patch on top of the OmacVM runtime. See [mac-linux-vm-2026-12.md](../../mac-linux-vm-2026-12.md) section 3.2.
