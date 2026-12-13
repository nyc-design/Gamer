# Gamer guest image, first draft. One definition builds the same Linux userspace for x86-64 and arm64.
# Linux hosts run it as a container; Mac and Windows hosts boot it as a VM disk (build-disk.sh).
# Build from the repository root: docker buildx build -f runtime/image/Dockerfile .
# See runtime/image/README.md for what is pinned, what is not, and what has been tested.

ARG ALARM_ROOTFS_URL=http://os.archlinuxarm.org/os/ArchLinuxARM-aarch64-latest.tar.gz
ARG MESA_SOURCE=download

# --- Base: official Arch on x86-64, Arch Linux ARM's own root filesystem on arm64 ---------------
FROM alpine:3.22 AS alarm-rootfs
ARG ALARM_ROOTFS_URL
RUN apk add --no-cache libarchive-tools curl \
 && mkdir /rootfs \
 && curl -fsSL "$ALARM_ROOTFS_URL" | bsdtar -xpf - -C /rootfs

FROM scratch AS base-arm64
COPY --from=alarm-rootfs /rootfs /
# The ALARM tarball ships a kernel and firmware for real boards; the VM needs only the kernel.
# It also has a user "alarm" with uid 1000, which the gamer user takes below. pacman cannot
# check free space or sandbox its downloads inside a container build.
RUN sed -i 's/^CheckSpace/#CheckSpace/; /^\[options\]/a DisableSandbox' /etc/pacman.conf \
 && pacman-key --init && pacman-key --populate archlinuxarm \
 && userdel -r alarm \
 && (pacman -Rdd --noconfirm linux-firmware linux-firmware-whence || pacman -Rdd --noconfirm linux-firmware || true)

FROM archlinux:base AS base-amd64
RUN pacman-key --init && pacman-key --populate archlinux

FROM base-${TARGETARCH} AS base
RUN pacman -Syu --noconfirm && pacman -Scc --noconfirm

# --- Builder: everything compiled from source is built here and copied out -----------------------
FROM base AS builder
RUN pacman -S --noconfirm --needed base-devel git rust clang cmake nasm pkgconf \
      pipewire wayland libxkbcommon libei libva mesa vulkan-headers vulkan-icd-loader \
 && useradd -m builder \
 && echo 'builder ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/builder
USER builder
WORKDIR /home/builder

# Mesa: the distribution's own package build, plus Gamer's guest patch series, so the result
# replaces the stock packages one for one. Patches go in between makepkg's prepare and build.
FROM builder AS build-mesa
ARG TARGETARCH
ARG MESA_ARCH_TAG=1-26.3.2-1
# Arch Linux ARM can lag one point release behind; the patch series targets this version.
ARG MESA_VERSION=26.3.2
COPY --chown=builder docs/research/patches/mesa/*.patch /home/builder/gamer-mesa-patches/
RUN if [ "$TARGETARCH" = amd64 ]; then \
      git clone --depth 1 --branch "$MESA_ARCH_TAG" https://gitlab.archlinux.org/archlinux/packaging/packages/mesa.git mesa-pkg; \
    else \
      git clone --depth 1 --filter=blob:none --sparse https://github.com/archlinuxarm/PKGBUILDs.git alarm \
      && git -C alarm sparse-checkout set extra/mesa && cp -r alarm/extra/mesa mesa-pkg \
      && sed -i "s/^pkgver=.*/pkgver=$MESA_VERSION/" mesa-pkg/PKGBUILD; \
    fi
WORKDIR /home/builder/mesa-pkg
RUN makepkg --syncdeps --noconfirm --nobuild --skipinteg --ignorearch \
 && cd src/mesa-*/ \
 && for patch in /home/builder/gamer-mesa-patches/*.patch; do echo "applying $patch"; patch -p1 < "$patch" || exit 1; done
RUN makepkg --noextract --nocheck --skipinteg --ignorearch --noconfirm \
 && mkdir /home/builder/out && mv ./*.pkg.tar.* /home/builder/out/ \
 && rm -f /home/builder/out/*-debug-*

# The Mesa packages come from one of two places. MESA_SOURCE=download (the default) takes the
# packages that .github/workflows/gamer-mesa.yml published for MESA_BUILD, so an image build does
# not compile Mesa. MESA_SOURCE=build compiles them here; gamer-mesa.yml uses that.
FROM scratch AS mesa-packages-build
COPY --from=build-mesa /home/builder/out/ /

FROM alpine:3.22 AS mesa-packages-fetch
ARG TARGETARCH
# Raise MESA_BUILD, then run gamer-mesa.yml, whenever the Mesa version or the patch series changes.
ARG MESA_BUILD=26.3.2-g1
RUN apk add --no-cache curl && mkdir /out \
 && curl -fsSL "https://github.com/nyc-design/Gamer/releases/download/gamer-mesa-$MESA_BUILD/gamer-mesa-$TARGETARCH.tar" | tar -xf - -C /out

FROM scratch AS mesa-packages-download
COPY --from=mesa-packages-fetch /out/ /

FROM mesa-packages-${MESA_SOURCE} AS mesa-packages

# Punktfunk, unmodified. Upstream publishes signed pacman packages for x86-64 only, so the image
# installs those on x86-64 and compiles the same release here on arm64. The files copied out are
# the ones upstream's package installs that the guest needs.
FROM builder AS build-punktfunk
ARG PUNKTFUNK_VERSION=0.49.0
RUN git clone --depth 1 --branch "v$PUNKTFUNK_VERSION" https://git.unom.io/unom/punktfunk.git
WORKDIR /home/builder/punktfunk
# Pass --build-arg CARGO_BUILD_JOBS=4 on a machine whose Docker VM has little memory.
ARG CARGO_BUILD_JOBS
# cargo's built-in git client stalls fetching the large windows-rs repository that the lock file names.
ENV CARGO_NET_GIT_FETCH_WITH_CLI=true
RUN cargo build --release --locked -p punktfunk-host -p punktfunk-encode-worker \
 && install -Dm755 -t /home/builder/out/usr/bin target/release/punktfunk-host target/release/punktfunk-encode-worker \
 && install -Dm644 -t /home/builder/out/usr/lib/udev/rules.d scripts/60-punktfunk.rules \
 && install -Dm644 scripts/punktfunk-modules.conf /home/builder/out/usr/lib/modules-load.d/punktfunk.conf \
 && install -Dm644 -t /home/builder/out/usr/lib/sysctl.d scripts/99-punktfunk-net.conf \
 && install -Dm644 -t /home/builder/out/usr/lib/systemd/user scripts/punktfunk-host.service \
 # The unit in the source tree starts a developer build in the home folder. Upstream's packages
 # repoint ExecStart with this same substitution (packaging/arch/PKGBUILD).
 && sed -i 's#%h/punktfunk/target/release/punktfunk-host#/usr/bin/punktfunk-host#' \
      /home/builder/out/usr/lib/systemd/user/punktfunk-host.service \
 && grep -q '^ExecStart=/usr/bin/punktfunk-host serve' /home/builder/out/usr/lib/systemd/user/punktfunk-host.service

FROM scratch AS punktfunk-files-arm64
COPY --from=build-punktfunk /home/builder/out/ /

# Nothing to copy on x86-64, where pacman installs Punktfunk in the image stage.
FROM scratch AS punktfunk-files-amd64
WORKDIR /usr

FROM punktfunk-files-${TARGETARCH} AS punktfunk-files

# vkSlang, the Vulkan layer that applies libretro shader presets at present.
FROM builder AS build-vkslang
ARG VKSLANG_COMMIT=061ebe2f2359a43b61e63454510b8bfc868f04ca
RUN git clone https://github.com/Ataraxsys/vkSlang.git && git -C vkSlang checkout "$VKSLANG_COMMIT"
WORKDIR /home/builder/vkSlang
RUN cargo build --release --locked -p vkslang
RUN mkdir -p /home/builder/out \
 && cp target/release/libvkslang.so /home/builder/out/ \
 && sed 's|"library_path": "[^"]*"|"library_path": "/usr/lib/vkslang/libvkslang.so"|' layer/vkslang.json > /home/builder/out/vkslang.json

# --- The image -------------------------------------------------------------------------------------
FROM base AS image
ARG TARGETARCH
# The kernel is only used when the image boots as a VM. linux-aarch64 is already in the ALARM base.
RUN pacman -S --noconfirm --needed \
      $( [ "$TARGETARCH" = amd64 ] && echo linux ) mkinitcpio \
      hyprland xdg-desktop-portal-hyprland xorg-xwayland \
      pipewire pipewire-pulse wireplumber rtkit libei \
      libva libva-utils vulkan-icd-loader vulkan-tools mesa-utils \
      rclone fuse3 uv openssh qemu-guest-agent sudo libfaketime \
      noto-fonts ttf-dejavu \
 && pacman -Scc --noconfirm

# Gamer's Mesa replaces the stock packages that are installed, and adds the Venus Vulkan driver.
RUN --mount=type=bind,from=mesa-packages,source=/,target=/mesa-out \
    cd /mesa-out && installed="" \
 && for file in *.pkg.tar.*; do \
      name=$(pacman -Qp "$file" | cut -d' ' -f1); \
      if pacman -Qq "$name" >/dev/null 2>&1 || [ "$name" = vulkan-virtio ]; then installed="$installed $file"; fi; \
    done \
 && echo "installing Gamer Mesa packages:$installed" \
 && pacman -U --noconfirm $installed \
 && sed -i '/^#IgnorePkg/a IgnorePkg = mesa vulkan-virtio vulkan-radeon vulkan-intel vulkan-nouveau vulkan-swrast vulkan-mesa-layers' /etc/pacman.conf

# Punktfunk: upstream's signed package on x86-64, the files compiled above on arm64. The version
# check fails the build when upstream's repository has moved past PUNKTFUNK_VERSION, so both
# architectures always carry the same release.
ARG PUNKTFUNK_VERSION=0.49.0
RUN if [ "$TARGETARCH" = amd64 ]; then \
      curl -fsS https://git.unom.io/api/packages/unom/arch/repository.key | pacman-key --add - \
      && pacman-key --lsign-key E0CA04465C99C936E0B0C6510A317015A34DDD69 \
      && printf '\n[punktfunk]\nServer = https://git.unom.io/api/packages/unom/arch/$repo/$arch\n' >> /etc/pacman.conf \
      && pacman -Sy --noconfirm punktfunk-host && pacman -Scc --noconfirm \
      && pacman -Q punktfunk-host | grep -q " $PUNKTFUNK_VERSION-" \
         || { echo "punktfunk-host is not $PUNKTFUNK_VERSION: $(pacman -Q punktfunk-host)"; exit 1; }; \
    fi
COPY --from=punktfunk-files / /
COPY --from=build-vkslang /home/builder/out/libvkslang.so /usr/lib/vkslang/libvkslang.so
COPY --from=build-vkslang /home/builder/out/vkslang.json /usr/share/vulkan/implicit_layer.d/vkslang.json

RUN useradd -m -u 1000 -G video,input,render,audio,wheel gamer \
 && echo 'gamer ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/gamer && chmod 440 /etc/sudoers.d/gamer \
 && mkdir -p /var/lib/systemd/linger && touch /var/lib/systemd/linger/gamer
COPY runtime/image/rootfs/ /
RUN chown -R gamer:gamer /home/gamer \
 # Nobody answers systemd-firstboot's console questions on a runtime machine, and it blocks boot.
 && ln -sf /usr/share/zoneinfo/UTC /etc/localtime && echo LANG=C.UTF-8 > /etc/locale.conf \
 && echo KEYMAP=us > /etc/vconsole.conf && systemctl mask systemd-firstboot.service \
 && systemctl enable getty@tty1 sshd systemd-networkd systemd-resolved qemu-guest-agent \
 && systemctl --global enable punktfunk-host.service pipewire.socket pipewire-pulse.socket wireplumber.service \
 && kernel=$(ls /usr/lib/modules | head -1) \
 && mkinitcpio -k "$kernel" -g /boot/initramfs-gamer.img \
 && pacman -Q > /usr/share/gamer-image-packages.txt

# As a container the image has no init of its own yet; the Linux host path is not tested.
USER gamer
WORKDIR /home/gamer
CMD ["/bin/bash"]
