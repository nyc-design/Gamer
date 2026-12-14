# Gamer patch for OmacVM's Mac runtime (virglrenderer)

`virgl-gamer-encode-fence-ring.patch` applies on top of OmacVM 3.7.0's patched virglrenderer 1.3.0, which is the tree that `app/runtime/build-qemu-gpu-runtime.sh` in the OmacVM source produces. It is the Mac counterpart of patch `0016` in Gamer's Windows fork (`nyc-design/try-omarchy-windows`, branch `gamer/venus-map-fix`), and it has the same design.

Without the patch, a fence that the guest creates on a context's own ring is treated like any other fence, and the guest's VA-API driver waits for one frame's fence before it submits the next frame. With the patch, a fence on a context ring that has carried a video encode is kept in a separate list (`video_ring_fences`). `vrend_renderer_poll` retires such a fence as soon as the newest frame queued before the fence has come back from VideoToolbox. The code is compiled only under `ENABLE_VIDEO_VIDEOTOOLBOX`.

The patch needs guest Mesa patch `0005-virgl-video-encode-fence.patch`, which makes the guest's VA-API driver create that ring fence. Mesa `0005` without this host patch is already correct, but slower.

To build it, run OmacVM's pinned build with `OMACVM_RUNTIME_KEEP_WORK=1`, apply the patch with `patch -p1` in `source/virglrenderer-1.3.0` of the kept tree, and run `ninja` in that tree's `build` directory. Then replace `lib/libvirglrenderer.1.dylib` in a copy of the runtime, point its libepoxy reference at `@loader_path/libepoxy.0.dylib` with `install_name_tool`, and sign it with `codesign -f -s -`. The exact commands are in the Mac section of `../../gpu-substrate-checkpoint.md`, together with the results.

This build is a development recipe. OmacVM's own virgl video regression tests have not been rerun with the patch, and the patch is not yet applied by a reproducible build step.
