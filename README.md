# a33-lean

Scripts to strip LineageOS down to the bare minimum on a Samsung Galaxy A33 5G (a33x).
Run them on the phone in Termux, with root.

- `lean.sh`: disables the dialer, messaging, contacts, camera, recorder, music, gallery, calendar, browser, updater, printing and screensavers. It also turns off animations, location and background Wi-Fi/Bluetooth scanning.
- `restore.sh`: re-enables everything `lean.sh` disabled.

Apps are disabled, not deleted, so everything can be undone.

## Run it

```
pkg install -y git
git clone https://github.com/YOUR_USERNAME/a33-lean
cd a33-lean
bash lean.sh
```

Then turn off **Camera access** and **Microphone access** in Quick Settings and reboot.

## Undo

```
bash restore.sh
```

## Warning

`lean.sh` disables the phone app, so emergency calls are not possible until you run `restore.sh`.


su -c "pm list packages -e" | sort > ~/enabled.txt
wc -l ~/enabled.txt
cat ~/enabled.txt


su -c "cmd package query-activities --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER" | grep / | cut -d/ -f1 | sort -u
