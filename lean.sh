#!/data/data/com.termux/files/usr/bin/bash
# LineageOS lean-down for Galaxy A33 5G - run in Termux (needs root)
# Disables (does NOT delete) apps and trims settings. Undo with restore.sh

if ! su -c true 2>/dev/null; then
  echo "Root not available. Grant Termux root access and try again."
  exit 1
fi

PKGS="
com.android.dialer
com.android.messaging
com.android.contacts
com.android.stk
org.lineageos.aperture
org.lineageos.recorder
org.lineageos.twelve
org.lineageos.eleven
org.lineageos.glimpse
org.lineageos.etar
org.lineageos.jelly
org.lineageos.audiofx
org.lineageos.updater
com.android.musicfx
com.android.printspooler
com.android.bips
com.android.egg
com.android.wallpaper.livepicker
com.android.dreams.basic
com.android.dreams.phototable
com.android.bookmarkprovider
com.android.calllogbackup
com.android.bluetoothmidiservice
"

echo "== Disabling apps =="
for p in $PKGS; do
  if su -c "pm list packages $p" | grep -qx "package:$p"; then
    su -c "pm disable-user --user 0 $p" >/dev/null 2>&1 && echo "disabled  $p" || echo "FAILED    $p"
  else
    echo "not found $p"
  fi
done

echo "== Trimming settings =="
su -c "settings put global window_animation_scale 0"
su -c "settings put global transition_animation_scale 0"
su -c "settings put global animator_duration_scale 0"
su -c "settings put secure location_mode 0"
su -c "settings put global wifi_scan_always_enabled 0"
su -c "settings put global ble_scan_always_enabled 0"
echo "animations off, location off, background Wi-Fi/Bluetooth scanning off"

echo
echo "Done. Now turn off Camera access and Microphone access in Quick Settings, then reboot."
