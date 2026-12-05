#!/data/data/com.termux/files/usr/bin/bash
# Re-enables everything lean.sh disabled and restores default animations.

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

for p in $PKGS; do
  su -c "pm enable $p" >/dev/null 2>&1 && echo "enabled   $p"
done

su -c "settings put global window_animation_scale 1"
su -c "settings put global transition_animation_scale 1"
su -c "settings put global animator_duration_scale 1"
echo "Done. Reboot the phone."
