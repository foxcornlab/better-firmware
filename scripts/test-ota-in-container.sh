#!/bin/sh
# Run only inside the dedicated, networkless throwaway test container.
set -eu
umask 077
[ -f /.dockerenv ] && [ -r /project/port/ota/better-firmware-ota ] || exit 2
mkdir -p /rom/usr/share/better-firmware /tmp/sysinfo /tmp/fixture /etc
# Fixed v0.2.0 -> v0.2.1 fixture. Bumping the shipping version must not
# change the installed baseline or the signed-update test cases below.
printf '%s\n' '{"schema":1,"board":"tplink,archer-c6-v3","target":"ramips/mt7621","config_epoch":1,"release_sequence":1,"tag":"v0.2.0"}' \
 >/rom/usr/share/better-firmware/version.json
echo 'tplink,archer-c6-v3' >/tmp/sysinfo/board_name
usign -G -p /rom/usr/share/better-firmware/release.pub -s /tmp/fixture/test.sec
cat >/usr/bin/curl <<'MOCK'
#!/bin/sh
out=
url=
while [ "$#" -gt 0 ]; do
 case "$1" in
  -o) shift; out=$1 ;;
  https://*) url=$1 ;;
 esac
 shift
done
case "$url" in
 https://api.github.com/repos/foxcornlab/better-firmware/releases/latest)
  cp /tmp/fixture/release.json "$out" ;;
 https://github.com/foxcornlab/better-firmware/releases/download/v0.2.1/better-firmware-ota.json)
  cp /tmp/fixture/better-firmware-ota.json "$out" ;;
 https://github.com/foxcornlab/better-firmware/releases/download/v0.2.1/better-firmware-ota.json.sig)
  cp /tmp/fixture/better-firmware-ota.json.sig "$out" ;;
 https://github.com/foxcornlab/better-firmware/releases/download/v0.2.1/better-firmware-v0.2.1-tplink_archer-c6-v3-sysupgrade.bin)
  cp /tmp/fixture/image "$out" ;;
 *) exit 22 ;;
esac
MOCK
cat >/sbin/sysupgrade <<'MOCK'
#!/bin/sh
if [ "$1" = -T ]; then [ -f "$2" ] && [ ! -f /tmp/fixture/reject-preflight ]; exit $?; fi
[ "$#" = 1 ] && [ -f "$1" ] || exit 1
echo "$1" >/tmp/fixture/install-called
MOCK
chmod 755 /usr/bin/curl /sbin/sysupgrade
printf '{"tag_name":"v0.2.1","draft":false,"prerelease":false}\n' >/tmp/fixture/release.json
dd if=/dev/zero of=/tmp/fixture/image bs=1024 count=1024 2>/dev/null
sha=$(sha256sum /tmp/fixture/image | cut -d ' ' -f1)
now=$(date +%s)
good=/tmp/fixture/good.json
cat >"$good" <<JSON
{"schema":1,"channel":"stable","kind":"sysupgrade","board":"tplink,archer-c6-v3","target":"ramips/mt7621","tag":"v0.2.1","release_sequence":2,"config_epoch":1,"asset":"better-firmware-v0.2.1-tplink_archer-c6-v3-sysupgrade.bin","bytes":1048576,"sha256":"$sha","source_commit":"aabbccddeeffaabbccddeeffaabbccddeeffaabb","source_bundle":"better-firmware-corresponding-source.tar.gz","source_sha256":"$sha","issued_at":$now,"expires_at":$((now+3600))}
JSON
m=/tmp/fixture/better-firmware-ota.json
sign() { usign -S -s /tmp/fixture/test.sec -m "$m" -x "$m.sig"; }
ready() { cp "$good" "$m"; sign; ota stage; expect ready; }
ota() { /bin/sh /project/port/ota/better-firmware-ota "$@"; }
expect() { [ "$(ota status | jsonfilter -e '@.update.state')" = "$1" ]; }
rejected() { if ota stage; then echo "bad release accepted"; exit 1; fi; expect error; test ! -f /tmp/fixture/install-called; }
ota discover
[ "$(ota status | jsonfilter -e '@.latest_release')" = v0.2.1 ]
ready
if ota install "$sha"; then echo "installed without recovery gate"; exit 1; fi
test ! -f /tmp/fixture/install-called
echo 'PASS: signed staging; installation locked by default'
for change in 's/tplink,archer-c6-v3/tplink,archer-a6-v3/' 's/"release_sequence":2/"release_sequence":1/' 's/"config_epoch":1/"config_epoch":2/' 's/"tag":"v0.2.1"/"tag":"v0.2.2"/' 's/"bytes":1048576/"bytes":17000000/' 's/"kind":"sysupgrade"/"kind":"factory"/' 's/"source_bundle":"better-firmware-corresponding-source.tar.gz"/"source_bundle":"wrong.tar.gz"/'; do
 sed "$change" "$good" >"$m"; sign; rejected
done
sed "s/\"expires_at\":$((now+3600))/\"expires_at\":$((now-1))/" "$good" >"$m"; sign; rejected
cp "$good" "$m"; sign; printf 'x' >>"$m"; rejected
cp "$good" "$m"; sign; printf 'x' >>/tmp/fixture/image; rejected
dd if=/dev/zero of=/tmp/fixture/image bs=1024 count=1024 2>/dev/null
cp "$good" "$m"; sign; touch /tmp/fixture/reject-preflight; rejected
rm /tmp/fixture/reject-preflight
echo 'PASS: target, rollback, compatibility, tag, size, image kind, source binding, expiry, signature, corrupt image and preflight'
ready; ota cancel; expect idle
ready; printf 'recovery-verified-v1\n' >/etc/better-firmware-ota.enabled
chmod 600 /etc/better-firmware-ota.enabled
wrong=$(printf '%064d' 1)
if ota install "$wrong"; then echo "installed a different hash"; exit 1; fi
test ! -f /tmp/fixture/install-called
ready; printf 'x' >>/tmp/better-firmware-ota/image.bin
if ota install "$sha"; then echo "installed a modified staged file"; exit 1; fi
test ! -f /tmp/fixture/install-called
ready; ota install "$sha"; expect installing
[ "$(cat /tmp/fixture/install-called)" = /tmp/better-firmware-ota/image.bin ]
echo 'PASS: cancel, exact approval digest, recheck before install and standard sysupgrade invocation (mock only)'
