import shlex

import pytest

# Asks unattended-upgrades itself whether it would install from an origin, so
# the test exercises its real pattern matching and macro substitution.
IS_ALLOWED_ORIGIN = """
import importlib.machinery, importlib.util, sys, types
import apt_pkg
sys.dont_write_bytecode = True
loader = importlib.machinery.SourceFileLoader("uu", "/usr/bin/unattended-upgrade")
uu = importlib.util.module_from_spec(importlib.util.spec_from_loader("uu", loader))
loader.exec_module(uu)
apt_pkg.init_config()
origin, archive, label, codename = sys.argv[1:]
release = types.SimpleNamespace(origin=origin, archive=archive, label=label,
                                codename=codename, component="main", site="")
print(uu.is_allowed_origin(release, uu.get_allowed_origins()))
"""


@pytest.mark.parametrize(
    "name",
    [
        ("unattended-upgrades"),
    ],
)
def test_packages_are_installed(host, name):
    package = host.package(name)
    assert package.is_installed


@pytest.mark.parametrize(
    "file,user,group,mode",
    [
        ("20auto-upgrades", "root", "root", 0o644),
        ("50unattended-upgrades", "root", "root", 0o644),
    ],
)
def test_config_files_exist(host, file, user, group, mode):
    config = host.file("/etc/apt/apt.conf.d/" + file)
    assert config.exists
    assert config.is_file
    assert config.user == user
    assert config.group == group
    assert config.mode == mode


def test_auto_upgrades_config_content(host):
    config = host.file("/etc/apt/apt.conf.d/20auto-upgrades")
    assert 'APT::Periodic::Update-Package-Lists "1";' in config.content_string
    assert 'APT::Periodic::Unattended-Upgrade "1";' in config.content_string


def test_autoclean_interval(host):
    # Debian 13 and Ubuntu 24.04 set it in molecule.yml, the others keep the default.
    interval = host.ansible.get_variables().get("unattended_autoclean_interval", 0)
    config = host.file("/etc/apt/apt.conf.d/20auto-upgrades").content_string
    assert f'APT::Periodic::AutocleanInterval "{interval}";' in config
    assert (
        host.check_output("apt-config shell V APT::Periodic::AutocleanInterval")
        == f"V='{interval}'"
    )


@pytest.mark.parametrize("pocket,allowed", [("security", True), ("backports", False)])
def test_allowed_origins(host, pocket, allowed):
    # Debian patterns match on codename, so the archive field is not checked.
    codename = host.system_info.codename
    if host.system_info.distribution == "ubuntu":
        release = ("Ubuntu", f"{codename}-{pocket}", "Ubuntu", codename)
    elif pocket == "security":
        release = (
            "Debian",
            "stable-security",
            "Debian-Security",
            f"{codename}-security",
        )
    else:
        release = (
            "Debian Backports",
            "stable-backports",
            "Debian Backports",
            f"{codename}-backports",
        )
    args = " ".join(shlex.quote(a) for a in (IS_ALLOWED_ORIGIN, *release))
    assert host.check_output(f"python3 -c {args}") == str(allowed)


def test_unattended_upgrades_config_content(host):
    config = host.file("/etc/apt/apt.conf.d/50unattended-upgrades")
    content = config.content_string
    assert "Unattended-Upgrade::Package-Blacklist" in content
    assert '"vim"' in content
    assert '"libc6"' in content
