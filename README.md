# 3-VM Vagrant demo

Three Ubuntu 22.04 arm64 VMs on QEMU. The frontend page shows connectivity status of each tier plus some static data.

| VM | Role | Stack | Host port |
|----|------|-------|-----------|
| `app` | frontend + backend | nginx serves `app/index.html`, proxies `/api/` to Flask (`app/app.py`, systemd unit `backend`) on :5000 | 8080 -> 80 |
| `db` | database | PostgreSQL, db `demo`, user/pass `demo`/`demo`, table `items` seeded by `db/init.sql` | 15432 -> 5432 |
| `files` | file server | nginx serving `/srv/files` (`files/data.json`) | 18080 -> 80 |

```
browser -> :8080 app (nginx -> Flask) --10.0.2.2:15432--> db (Postgres)
                                      --10.0.2.2:18080--> files (nginx)
```

`GET /api/status` returns `{backend, db, files, items, file_data}`. Each check has a 2s timeout, so one dead tier doesn't break the page.

## Networking note
QEMU user-mode NAT: VMs can't reach each other directly, but every guest reaches the host at `10.0.2.2`. The backend therefore talks to the DB and file server through the host-forwarded ports above. This is not a real VM-to-VM LAN. For one, use `socket_vmnet`, or VMware/Parallels with a `private_network`.

## Prerequisites
```
brew install qemu
vagrant plugin install vagrant-qemu
```

## Usage
Run everything from this directory (`vagrant` only sees the Vagrantfile in the current dir).
```
vagrant up db files app     # start app last
open http://localhost:8080
vagrant status
vagrant ssh app             # or db / files
vagrant halt                # stop all
vagrant destroy             # delete all VMs
```

## Verify
- `curl -s localhost:8080/api/status` -> `backend`, `db`, `files` all `true`, 3 items, `file_data`.
- `vagrant halt db`, refresh the page: the Database badge goes red, the others stay green. `vagrant up db` restores it.

## Troubleshooting
- **`app` provisioning fails on first `up`** (dpkg lock): Ubuntu's first-boot upgrade is still running on the small VM. Wait a few minutes, then `vagrant provision app`.
- **502 right after provisioning**: the backend takes a few seconds to start.
- **"forwarded port to 50022 already in use"**: each VM needs its own `qe.ssh_port` (set in the Vagrantfile: 50022/50023/50024).
- **`vagrant ssh` says no environment/machine**: you're in the wrong directory.

## Not included
No auth, TLS, HA or tests. DB credentials are demo-only and the DB is reachable only through a local forwarded port.
