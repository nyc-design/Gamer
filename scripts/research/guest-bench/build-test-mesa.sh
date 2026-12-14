# Builds a virgl-only Mesa VA driver inside a running guest, to try a candidate Mesa patch without
# rebuilding the image. Applies the image's patch series plus every /tmp/candidate-*.patch and
# installs to /opt/mesa-test. Use it with LIBVA_DRIVERS_PATH=/opt/mesa-test/lib/dri.
# The guest disk is a throwaway overlay, so nothing here reaches an image.
set -euo pipefail
version=26.3.2
series=https://raw.githubusercontent.com/nyc-design/Gamer/runtime/guest-image/docs/research/patches/mesa
pacman -Sy --noconfirm --needed base-devel meson ninja python-mako python-yaml python-packaging \
  libva libdrm wayland wayland-protocols libglvnd expat zstd glslang >/tmp/mesa-test-pacman.log 2>&1
mkdir -p /var/tmp/mesa-test && cd /var/tmp/mesa-test
[ -d mesa-$version ] || curl -fsSL https://archive.mesa3d.org/mesa-$version.tar.xz | tar -xJf -
cd mesa-$version
if [ ! -f .patched ]; then
  for name in 0001-vl-compositor-rgb-to-yuv-csc 0004-vl-compositor-upload-constants 0005-virgl-video-encode-fence; do
    curl -fsSL "$series/$name.patch" | patch -p1
  done
  for candidate in /tmp/candidate-*.patch; do patch -p1 < "$candidate"; done
  touch .patched
fi
[ -d build ] || meson setup build --prefix=/opt/mesa-test -Dbuildtype=release -Db_ndebug=true \
  -Dgallium-drivers=virgl -Dvulkan-drivers= -Dgallium-va=enabled -Dvideo-codecs=all \
  -Dplatforms=wayland -Dglx=disabled -Degl=enabled -Dgbm=enabled -Dgles2=enabled -Dllvm=disabled \
  -Dgallium-rusticl=false >/tmp/mesa-test-setup.log 2>&1
ninja -C build install >/tmp/mesa-test-build.log 2>&1
ls -la /opt/mesa-test/lib/dri/ | grep -i video
echo MESA-TEST-BUILT
