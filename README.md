# Lumen

Silo client for CoreELEC / Kodi 21. It direct-plays the original file and does not change passthrough.

Repo: https://github.com/unknownvampyre/lumen

## Install on the box

Do not add `install-pack.zip` as a source. It is a zip packed inside another zip, so Kodi opens it and then installs nothing. No error.

Download these two files and put them on a USB stick, or in the box Downloads folder:

- https://github.com/unknownvampyre/lumen/raw/main/docs/repository.lumen-1.0.0.zip
- https://github.com/unknownvampyre/lumen/raw/main/docs/skin.lumen-1.5.9.zip

1. Settings → System → Add-ons → turn **Unknown sources** on.
2. Settings → Add-ons → **Install from zip file** → `repository.lumen-1.0.0.zip`. Wait for the installed note.
3. Install from zip file again → `skin.lumen-1.5.9.zip`.
4. Settings → Interface → Skin → Lumen.
5. The account signs in by itself. Choose a profile when Who's watching? opens. Do not change player or passthrough settings.

Use Install from zip file. Pressing OK on a zip in File manager does not install it.

After the repository is installed, Kodi updates the skin by itself.
