# 3 VMs: app (frontend+backend), db (postgres), files (nginx file server).
# QEMU user-mode NAT: VMs can't see each other, but all reach the host at 10.0.2.2,
# so db/files are exposed as host-forwarded ports and the backend dials those.
# ponytail: not a real VM-to-VM LAN; use socket_vmnet / VMware private_network if needed.
Vagrant.configure("2") do |config|
  config.vm.box = "perk/ubuntu-2204-arm64"
  config.vm.synced_folder ".", "/vagrant", type: "rsync", rsync__exclude: [".vagrant/"]
  config.vm.provider "qemu" do |qe|
    qe.memory = "768"
  end

  config.vm.define "db" do |m|
    m.vm.hostname = "db"
    m.vm.provider("qemu") { |qe| qe.ssh_port = "50022" }
    m.vm.network "forwarded_port", guest: 5432, host: 15432
    m.vm.provision "shell", inline: <<~'SH'
      export DEBIAN_FRONTEND=noninteractive
      apt-get -o DPkg::Lock::Timeout=600 update -qq && apt-get -o DPkg::Lock::Timeout=600 install -y -qq postgresql
      CONF=$(ls -d /etc/postgresql/*/main)
      sed -i "s/^#\?listen_addresses.*/listen_addresses = '*'/" $CONF/postgresql.conf
      grep -q 10.0.2.0 $CONF/pg_hba.conf || echo "host all demo 10.0.2.0/24 scram-sha-256" >> $CONF/pg_hba.conf
      systemctl restart postgresql
      sudo -u postgres psql -tc "select 1 from pg_roles where rolname='demo'" | grep -q 1 || sudo -u postgres psql -c "create user demo password 'demo'"
      sudo -u postgres psql -tc "select 1 from pg_database where datname='demo'" | grep -q 1 || sudo -u postgres createdb -O demo demo
      sudo -u postgres psql -d demo -f /vagrant/db/init.sql
    SH
  end

  config.vm.define "files" do |m|
    m.vm.hostname = "files"
    m.vm.provider("qemu") { |qe| qe.ssh_port = "50023" }
    m.vm.network "forwarded_port", guest: 80, host: 18080
    m.vm.provision "shell", inline: <<~'SH'
      export DEBIAN_FRONTEND=noninteractive
      apt-get -o DPkg::Lock::Timeout=600 update -qq && apt-get -o DPkg::Lock::Timeout=600 install -y -qq nginx
      mkdir -p /srv/files && cp /vagrant/files/* /srv/files/
      sed -i 's#root /var/www/html;#root /srv/files;#' /etc/nginx/sites-available/default
      systemctl restart nginx
    SH
  end

  config.vm.define "app" do |m|
    m.vm.hostname = "app"
    m.vm.provider("qemu") { |qe| qe.ssh_port = "50024" }
    m.vm.network "forwarded_port", guest: 80, host: 8080
    m.vm.provision "shell", inline: <<~'SH'
      export DEBIAN_FRONTEND=noninteractive
      apt-get -o DPkg::Lock::Timeout=600 update -qq && apt-get -o DPkg::Lock::Timeout=600 install -y -qq nginx python3-flask python3-psycopg2
      cp /vagrant/app/index.html /var/www/html/index.html
      cat > /etc/nginx/sites-available/default <<'EOF2'
server {
  listen 80 default_server;
  root /var/www/html;
  location /api/ { proxy_pass http://127.0.0.1:5000; }
}
EOF2
      cat > /etc/systemd/system/backend.service <<'EOF2'
[Unit]
Description=demo backend
After=network.target
[Service]
Environment=DB_HOST=10.0.2.2 DB_PORT=15432 FILES_URL=http://10.0.2.2:18080
ExecStart=/usr/bin/python3 /vagrant/app/app.py
Restart=always
[Install]
WantedBy=multi-user.target
EOF2
      systemctl daemon-reload && systemctl enable backend && systemctl restart backend nginx
    SH
  end
end
