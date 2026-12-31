# Lumen

Silo client for CoreELEC / Kodi 21. It direct-plays the original file and does not change passthrough.

Repo: https://github.com/unknownvampyre/lumen

## Install on the box

Do not add `install-pack.zip` as a source. It is a zip packed inside another zip, so Kodi opens it and then installs nothing. No error.

Download these two files and put them on a USB stick, or in the box Downloads folder. Paste the address into Install from zip file. Do not use a github.com link. That address bounces, and the box reports it as a failed connection.

- https://raw.githubusercontent.com/unknownvampyre/lumen/main/docs/repository.lumen.zip
- https://raw.githubusercontent.com/unknownvampyre/lumen/main/docs/skin.lumen.zip

1. Settings → System → Add-ons → turn **Unknown sources** on.
2. Settings → Add-ons → **Install from zip file** → `repository.lumen.zip`. Wait for the installed note.
3. Install from zip file again → `skin.lumen.zip`.
4. Settings → Interface → Skin → Lumen.
5. The account signs in by itself. Choose a profile when Who's watching? opens. Do not change player or passthrough settings.

Use Install from zip file. Pressing OK on a zip in File manager does not install it.

After the repository is installed, Kodi updates the skin by itself.
