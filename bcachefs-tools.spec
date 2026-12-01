%undefine _debugsource_packages

Name: bcachefs-tools
Version: 1.39.7
Release: 1
# repository: https://evilpiepirate.org/git/bcachefs-tools.git
Source0: https://github.com/koverstreet/bcachefs-tools/archive/refs/tags/v%{version}.tar.gz
Source1: bcachefs-tools-%{version}-vendor.tar.xz
# Userspace bio iterator keeps bi_bvec_done. Kernel 7.3 renamed it.
Patch0: bcachefs-tools-userspace-bvec.patch
# Link nongnu libunwind.so.8. libunwind.so is LLVM's unwinder.
Patch1: bcachefs-tools-libunwind.patch
# Official download location
#Source0: https://evilpiepirate.org/bcachefs-tools/bcachefs-tools-VERSION.tar.zst
# Not using this right now because of https://github.com/koverstreet/bcachefs-tools/issues/170
Summary: Tools for working with the bcachefs filesystem
URL: https://bcachefs.org/
License: GPL-2.0
Group: System
BuildRequires: cargo
BuildRequires: rust
BuildRequires: make
BuildRequires: clang-devel
BuildRequires: rust-bindgen-cli
BuildRequires: pkgconfig(blkid)
BuildRequires: pkgconfig(uuid)
BuildRequires: pkgconfig(liburcu)
BuildRequires: pkgconfig(libsodium)
BuildRequires: pkgconfig(zlib)
BuildRequires: pkgconfig(liblz4)
BuildRequires: pkgconfig(libzstd)
BuildRequires: pkgconfig(libudev)
BuildRequires: pkgconfig(libkeyutils)
BuildRequires: pkgconfig(libunwind)
BuildRequires: pkgconfig(bash-completion)
BuildRequires: pkgconfig(systemd)
BuildRequires: pkgconfig(dracut)
BuildRequires: libaio-devel

%description
Tools for working with the bcachefs filesystem

%prep
%autosetup -p1 -a1
echo "%{version}" > .version
mkdir -p .cargo
cat > .cargo/config.toml << 'EOF'
[source.crates-io]
replace-with = "vendored-sources"

[source."git+https://github.com/koverstreet/fuser?branch=destroy-before-reply"]
git = "https://github.com/koverstreet/fuser"
branch = "destroy-before-reply"
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "vendor"
EOF

%build
export CARGO_NET_OFFLINE=true
export LIBCLANG_PATH=%{_libdir}
%make_build PREFIX=%{_prefix} ROOT_SBINDIR=%{_sbindir} VERSION=%{version} CARGO_ARGS="--locked --offline"

%install
export CARGO_NET_OFFLINE=true
export LIBCLANG_PATH=%{_libdir}
%make_install PREFIX=%{_prefix} ROOT_SBINDIR=%{_sbindir} VERSION=%{version} CARGO_ARGS="--locked --offline"

# Debian initramfs hook. The dracut module is installed instead.
rm -rf %{buildroot}%{_datadir}/initramfs-tools
# DKMS sources are not shipped. bcachefs is built with the kernel.
rm -rf %{buildroot}/usr/src/bcachefs-%{version}

%files
%{_sbindir}/bcachefs
%{_sbindir}/fsck.bcachefs
%{_sbindir}/fsck.fuse.bcachefs
%{_sbindir}/fsck.fuseblk.bcachefs
%{_sbindir}/mkfs.bcachefs
%{_sbindir}/mkfs.fuse.bcachefs
%{_sbindir}/mkfs.fuseblk.bcachefs
%{_sbindir}/mount.bcachefs
%{_sbindir}/mount.fuse.bcachefs
%{_sbindir}/mount.fuseblk.bcachefs
%{_mandir}/man8/bcachefs.8*
%{_udevrulesdir}/64-bcachefs.rules
%{_datadir}/bash-completion/completions/bcachefs
%{_unitdir}/bcachefs-wait-devices@.service
%{_systemdgeneratordir}/bcachefs-mount-generator
%{_prefix}/lib/dracut/modules.d/90bcachefs
