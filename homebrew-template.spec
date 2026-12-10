# SPDX-FileCopyrightText: Copyright 2026 Daniel Hast
#
# SPDX-License-Identifier: Apache-2.0

# The homebrew repo contains some files with invalid rpaths, but they're just test files
# that aren't used by anything at runtime.
%global __brp_check_rpaths %{nil}

# Skip steps that could modify the contents of the homebrew repo.
%global __brp_add_determinism /usr/bin/true
%global __brp_linkdupes /usr/bin/true
%global __brp_mangle_shebangs %{nil}
%global debug_package %{nil}

%define homebrew_installer_commit 1ab2a262b99a9ad41ad610719358647902ede66a
%define build_timestamp %(date -u '+%%y%%m%%d%%H')

Name:           homebrew
Version:        @@VERSION@@
Release:        %{build_timestamp}
Summary:        The Missing Package Manager for macOS (or Linux)

License:        Apache-2.0 AND BSD-2-Clause
URL:            https://github.com/secureblue/homebrew
Source0:        homebrew-@@VERSION@@.tar.gz
Source1:        homebrew-install.sh
Source2:        homebrew-brew-git.tar.gz

BuildRequires:  curl >= 7.41.0
BuildRequires:  git-core >= 2.7.0
BuildRequires:  systemd-rpm-macros
Requires:       curl >= 7.41.0
Requires:       gcc
Requires:       git-core >= 2.7.0
Requires:       zstd
%{?systemd_requires}
Recommends:     brew-proxy

# Filter out unwanted automatic dependencies. For documentation, see:
# https://docs.fedoraproject.org/en-US/packaging-guidelines/AutoProvidesAndRequiresFiltering/
%global __requires_exclude_from ^%{_datadir}/homebrew/.linuxbrew/Homebrew/((.*/)?\\..*|.*\\.swift|Library/Homebrew/test(_bot)?/.*)$

%description
Homebrew installs the stuff you need that Apple (or your Linux system) didn't.

%prep
%setup -C
cp -a %{SOURCE1} .
patch -p0 < homebrew-install.patch
%setup -T -D -a 2

%build
mkdir .linuxbrew
env -i \
    HOME=/home/linuxbrew \
    PATH=/usr/bin:/bin:/usr/sbin:/sbin \
    NONINTERACTIVE=1 \
    HOMEBREW_BREW_LOCAL_GIT_REMOTE="${PWD}/brew.git" \
    /bin/bash ./homebrew-install.sh --path="${PWD}/.linuxbrew"
chmod -R a+rX,go-w .linuxbrew

%install
# main brew installation
mkdir -m 755 -p %{buildroot}%{_datadir}/homebrew
cp -a .linuxbrew %{buildroot}%{_datadir}/homebrew

# brew environment settings
install -Dp -m 644 -t %{buildroot}%{_sysconfdir}/homebrew etc/homebrew/brew.env

# systemd units for automatic brew updates
install -Dp -m 644 -t %{buildroot}%{_unitdir} usr/lib/systemd/system/*

# brew shell environment and completions
install -Dp -m 644 -t %{buildroot}%{_sysconfdir}/profile.d etc/profile.d/brew*.sh
install -Dp -m 644 -t %{buildroot}%{_datadir}/fish/vendor_conf.d usr/share/fish/vendor_conf.d/brew-fish-completions.fish
install -Dp -m 644 -t %{buildroot}%{_sysconfdir}/bash_completion.d etc/bash_completion.d/brew-bash-completions.sh
install -Dp -m 755 -t %{buildroot}%{_libexecdir}/homebrew usr/libexec/homebrew/removed-command
cp -a usr/libexec/homebrew/removed-commands %{buildroot}%{_libexecdir}/homebrew/

# systemd-sysusers
install -Dp -m 644 -t %{buildroot}%{_sysusersdir} usr/lib/sysusers.d/homebrew.conf

# systemd-tmpfiles
install -Dp -m 644 -t %{buildroot}%{_tmpfilesdir} usr/lib/tmpfiles.d/homebrew.conf

%post
%systemd_post brew-update.service
%systemd_post brew-update.timer
%systemd_post brew-upgrade.service
%systemd_post brew-upgrade.timer

%preun
%systemd_preun brew-update.service
%systemd_preun brew-update.timer
%systemd_preun brew-upgrade.service
%systemd_preun brew-upgrade.timer

%postun
%systemd_postun_with_reload brew-update.service
%systemd_postun_with_restart brew-update.timer
%systemd_postun_with_reload brew-upgrade.service
%systemd_postun_with_restart brew-upgrade.timer

%files
%doc README.md
%{_datadir}/homebrew
%{_unitdir}/brew-update.service
%{_unitdir}/brew-update.timer
%{_unitdir}/brew-upgrade.service
%{_unitdir}/brew-upgrade.timer
%{_datadir}/fish/vendor_conf.d/brew-fish-completions.fish
%{_libexecdir}/homebrew
%{_sysusersdir}/homebrew.conf
%{_tmpfilesdir}/homebrew.conf
%config(noreplace) %{_sysconfdir}/homebrew
%config(noreplace) %{_sysconfdir}/profile.d/brew.sh
%config(noreplace) %{_sysconfdir}/bash_completion.d/brew-bash-completions.sh

%changelog
# Changelog entries automatically generated from upstream releases
