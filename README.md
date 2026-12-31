# Lumen

Silo client for CoreELEC / Kodi 21. It direct-plays the original file and does not change passthrough.

Repo: https://github.com/unknownvampyre/lumen

## Install on the box

Do not add `install-pack.zip` as the source. That address is a file, so Kodi tries to open it as a server and reports "Couldn't connect to network server."

1. File manager → Add source.
2. Paste `https://raw.githack.com/unknownvampyre/lumen/4f48589fdd6f8fbc1c159680ff609b4912b22013/docs/`
3. Name it Lumen. Keep the slash at the end.
4. Add-ons → Install from zip file → Lumen → `repository.lumen-1.0.0.zip`
5. Install from zip file again → Lumen → `skin.lumen-1.5.9.zip`
6. Settings → Interface → Skin → Lumen.
7. The account signs in by itself. Choose a profile when Who's watching? opens. Do not change player or passthrough settings.

After that, Kodi updates the skin from this repository.
