# Lumen

Silo client for CoreELEC / Kodi 21. It direct-plays the original file and does not change passthrough.

Repo: https://github.com/unknownvampyre/lumen

## Install on the box

The file Kodi can browse is:

`https://unknownvampyre.github.io/lumen/`

Do not add `install-pack.zip` as a source. That file is a zip inside a zip, and Kodi opens it and then installs nothing.

1. Settings → System → Add-ons → turn **Unknown sources** on.
2. Settings → File manager → Add source.
3. Paste `https://unknownvampyre.github.io/lumen/` and name it Lumen. Keep the slash at the end.
4. Settings → Add-ons → **Install from zip file** → Lumen → `repository.lumen-1.0.0.zip`. Wait for the "installed" note.
5. Install from zip file again → Lumen → `skin.lumen-1.5.7.zip`.
6. Settings → Interface → Skin → Lumen.
7. Sign in on the TV and choose Fam. Do not change player or passthrough settings.

Use Install from zip file. Pressing OK on a zip in File manager does not install it.

After the repository is installed, Kodi updates the skin by itself.
