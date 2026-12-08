[![tests](https://github.com/boutetnico/ansible-role-unattended-upgrades/workflows/Test%20ansible%20role/badge.svg)](https://github.com/boutetnico/ansible-role-unattended-upgrades/actions?query=workflow%3A%22Test+ansible+role%22)
[![Ansible Galaxy](https://img.shields.io/badge/galaxy-boutetnico.unattended_upgrades-blue.svg)](https://galaxy.ansible.com/boutetnico/unattended_upgrades)

ansible-role-unattended-upgrades
================================

This role installs and configures unattended-upgrades.

Requirements
------------

Ansible 2.10 or newer.

Supported Platforms
-------------------

- [Debian - 12 (Bookworm)](https://wiki.debian.org/DebianBookworm)
- [Debian - 13 (Trixie)](https://wiki.debian.org/DebianTrixie)
- [Ubuntu - 22.04 (Jammy Jellyfish)](http://releases.ubuntu.com/22.04/)
- [Ubuntu - 24.04 (Noble Numbat)](http://releases.ubuntu.com/24.04/)

Role Variables
--------------

| Variable                      | Required | Default               | Choices | Comments                                          |
|-------------------------------|----------|-----------------------|---------|---------------------------------------------------|
| unattended_dependencies       | true     | `unattended-upgrades` | string  |                                                   |
| unattended_package_blacklist  | true     | `[]`                  | list    |                                                   |
| unattended_autoclean_interval | false    | `0`                   | string  | `APT::Periodic::AutocleanInterval`                |

apt deletes the cached packages it can no longer download every
`unattended_autoclean_interval` (days, or `12h`, `1d`, `always`; `0` never).
unattended-upgrades removes its own downloads, so the cache only grows from
failed runs and from `apt-get`.

Dependencies
------------

None

Example Playbook
----------------

    - hosts: all
      roles:
        - role: ansible-role-unattended-upgrades

Testing
-------

    molecule test

License
-------

MIT

Author Information
------------------

[@boutetnico](https://github.com/boutetnico)
