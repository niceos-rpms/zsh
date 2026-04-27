%global debug_package %{nil}

Name:           zsh
Version:        5.9
Release:        1%{?dist}
Summary:        Zsh - a powerful command line shell for Unix-like operating systems
Summary(ru):    Zsh — мощная командная оболочка для Unix-подобных операционных систем

License:        MIT
URL:            https://zsh.org
Source0:        https://www.zsh.org/pub/%{name}-%{version}.tar.xz
Source1:        zprofile.rhs
Source2:        zshrc

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  (coreutils or coreutils-selinux)
BuildRequires:  binutils
BuildRequires:  diffutils
BuildRequires:  elfutils
BuildRequires:  gawk
BuildRequires:  gcc
BuildRequires:  libcap-devel
BuildRequires:  make
BuildRequires:  ncurses-devel
BuildRequires:  patch
BuildRequires:  sed
BuildRequires:  tar
BuildRequires:  texinfo
# BuildRequires: linux-api-headers

Requires:       (coreutils or coreutils-selinux)
Requires(post): /bin/grep
Requires(postun): /bin/grep

Provides:       /bin/%{name}

%description
Zsh is a powerful interactive shell and scripting language for Unix-like
operating systems. It offers advanced completion, extensive customization via
modules, themes, and plugins, and many usability improvements compared to
traditional Bourne-like shells.

%description -l ru
Zsh — мощная командная оболочка и язык сценариев для Unix-подобных систем. Она
предлагает продвинутые возможности автодополнения, широкую настраиваемость через
модули, темы и плагины, а также множество улучшений удобства по сравнению с
традиционными оболочками семейства Bourne.

%prep
%autosetup -p1

%build
sed -e 's/set_from_init_file/texinfo_&/' \
    -i Doc/Makefile.in

sed -e 's/^main/int &/' \
    -e 's/exit(/return(/' \
    -i aczsh.m4 configure.ac &&

sed -e 's/test = /&(char**)/' \
    -i configure.ac &&

autoconf

sed -e 's|/etc/z|/etc/zsh/z|g' \
    -i Doc/*.*

%configure \
    --prefix=/usr \
    --sysconfdir=/etc/zsh \
    --enable-etcdir=/etc/zsh \
    --enable-cap \
    --enable-gdbm \
    --with-tcsetpgrp \
    --enable-maildir-support

%make_build

%install
%make_install %{?_smp_mflags} install.info \
    fndir=%{_datadir}/%{name}/%{version}/functions \
    sitefndir=%{_datadir}/%{name}/site-functions \
    scriptdir=%{_datadir}/%{name}/%{version}/scripts \
    sitescriptdir=%{_datadir}/%{name}/scripts \
    runhelpdir=%{_datadir}/%{name}/%{version}/help

rm -f %{buildroot}%{_bindir}/%{name}-%{version} \
      %{buildroot}%{_infodir}/dir

install -d %{buildroot}%{_sysconfdir}/skel

for i in %{SOURCE1}; do
  install -m 0644 $i %{buildroot}%{_sysconfdir}/"$(basename $i .rhs)"
done

install -m 0644 %{SOURCE2} %{buildroot}%{_sysconfdir}/skel/.zshrc

for i in checkmail harden run-help zcalc zkbd \
         test-repo-git-rebase-{apply,merge} _path_files; do
  sed -i -e 's!/usr/local/bin/zsh!%{_bindir}/zsh!' \
      %{buildroot}%{_datadir}/%{name}/%{version}/functions/$i
  chmod +x %{buildroot}%{_datadir}/%{name}/%{version}/functions/$i
done

sed -i "s!%{buildroot}%{_datadir}/%{name}/%{version}/help!%{_datadir}/%{name}/%{version}/help!" \
    %{buildroot}%{_datadir}/%{name}/%{version}/functions/{run-help,_run-help}

%if 0%{?with_check}
%check
make check %{_smp_mflags}
%endif

%post
if [ "$1" = 1 ]; then
  if [ ! -f %{_sysconfdir}/shells ] ; then
    echo "%{_bindir}/%{name}" > %{_sysconfdir}/shells
    echo "/bin/%{name}" >> %{_sysconfdir}/shells
  else
    grep -q "^%{_bindir}/%{name}$" %{_sysconfdir}/shells || echo "%{_bindir}/%{name}" >> %{_sysconfdir}/shells
    grep -q "^/bin/%{name}$" %{_sysconfdir}/shells || echo "/bin/%{name}" >> %{_sysconfdir}/shells
  fi
fi

%preun

%postun
if [ "$1" = 0 ] && [ -f %{_sysconfdir}/shells ] ; then
  sed -i '\!^%{_bindir}/%{name}$!d' %{_sysconfdir}/shells
  sed -i '\!^/bin/%{name}$!d' %{_sysconfdir}/shells
fi

%files
%attr(0755,root,root) %{_bindir}/%{name}
%{_mandir}/*
%{_infodir}/*
%{_libdir}/%{name}/*
%{_datadir}/%{name}/*
%config(noreplace) %{_sysconfdir}/skel/.z*
%config(noreplace) %{_sysconfdir}/z*

%changelog
* Fri Jan 09 2026 NiceOS Team <niceos@ncsgp.ru> - 5.9-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
