import sys

import xbmc
import xbmcplugin
import xbmcgui
import xbmcvfs

sys.path.insert(0, xbmcvfs.translatePath("special://home/addons/skin.lumen/resources/lib"))
import silo


def _item(entry, playable=False):
    li = xbmcgui.ListItem(label=entry.get("title") or "Untitled", label2=entry.get("meta") or "")
    art = {}
    if entry.get("poster"):
        art["poster"] = entry["poster"]
        art["thumb"] = entry["poster"]
    if entry.get("type") == "episode" and entry.get("still"):
        art["thumb"] = entry["still"]
        art["fanart"] = entry["still"]
    elif entry.get("fanart"):
        art["fanart"] = entry["fanart"]
        art["thumb"] = art.get("thumb") or entry["fanart"]
    if entry.get("logo"):
        art["clearlogo"] = entry["logo"]
    if art:
        li.setArt(art)
    tag = li.getVideoInfoTag()
    tag.setTitle(entry.get("title") or "")
    tag.setPlot(entry.get("plot") or "")
    if entry.get("year"):
        tag.setYear(int(entry["year"]))
    if entry.get("genres"):
        tag.setGenres(entry["genres"])
    if entry.get("score"):
        try:
            tag.setRating(float(entry["score"]))
        except (TypeError, ValueError):
            pass
    media = {"movie": "movie", "episode": "episode", "series": "tvshow", "season": "season", "boxset": "set"}.get(entry.get("type"), "video")
    tag.setMediaType(media)
    duration = int(entry.get("duration") or 0)
    position = float(entry.get("position") or 0)
    if duration:
        tag.setDuration(duration)
    if duration and position > 8:
        tag.setResumePoint(position, float(duration))
    if entry.get("played"):
        tag.setPlaycount(1)
    if entry.get("series"):
        tag.setTvShowTitle(entry["series"])
    if entry.get("season") is not None:
        tag.setSeason(int(entry["season"]))
    if entry.get("episode") is not None:
        tag.setEpisode(int(entry["episode"]))
    li.setProperty("silo_id", entry.get("id") or "")
    li.setProperty("meta", entry.get("meta") or "")
    li.setProperty("hero", entry.get("hero") or entry.get("meta") or "")
    li.setProperty("badge", entry.get("badges") or "")
    li.setProperty("IsPlayable", "true" if playable else "false")
    return li


def _add(handle, entry):
    url = "plugin://skin.lumen/?mode=open&id=%s" % entry.get("id")
    xbmcplugin.addDirectoryItem(handle, url, _item(entry), isFolder=False)


def run(argv):
    handle = int(argv[1])
    params = {}
    if len(argv) > 2 and argv[2].startswith("?"):
        params = dict(part.split("=", 1) for part in argv[2][1:].split("&") if "=" in part)
    import urllib.parse
    params = {key: urllib.parse.unquote(value) for key, value in params.items()}
    mode = params.get("mode") or "row"
    if mode == "open":
        xbmc.executebuiltin("RunScript(skin.lumen,open,%s)" % (params.get("id") or ""))
        xbmcplugin.endOfDirectory(handle, succeeded=False)
        return
    if mode == "signin":
        xbmc.executebuiltin("RunScript(skin.lumen,profiles)")
        xbmcplugin.endOfDirectory(handle, succeeded=False)
        return
    xbmcplugin.setContent(handle, "videos")
    xbmcplugin.addSortMethod(handle, xbmcplugin.SORT_METHOD_NONE)
    if not silo.signed_in():
        li = xbmcgui.ListItem(label="Sign in to Silo")
        li.setProperty("silo_id", "")
        xbmcplugin.addDirectoryItem(handle, "plugin://skin.lumen/?mode=signin", li, isFolder=False)
        xbmcplugin.endOfDirectory(handle)
        return
    titles = {
        "history": "History",
        "watchlist": "Watchlist",
        "favorites": "Favorites",
        "foryou": "For You",
        "sets": "Box sets",
        "search": params.get("q") or "Search",
        "calendar": {"following": "Following", "trending": "Trending", "all": "Calendar"}.get(params.get("filter") or "all", "Calendar"),
        "browse": params.get("name") or "Library",
    }
    if mode in titles:
        xbmcplugin.setPluginCategory(handle, titles[mode])
    try:
        if mode == "row":
            home = silo.load_json("home.json", {})
            rows = home.get("rows") or []
            index = int(params.get("n") or "0")
            row = rows[index] if 0 <= index < len(rows) else {"items": []}
            for entry in row.get("items") or []:
                _add(handle, entry)
        elif mode == "browse":
            for entry in silo.browse(params.get("type") or "movie", params.get("library") or ""):
                _add(handle, entry)
        elif mode == "search":
            query = params.get("q") or ""
            for entry in silo.search(query):
                _add(handle, entry)
            for entry in silo.box_sets(query):
                _add(handle, entry)
        elif mode == "sets":
            for entry in silo.box_sets(params.get("q") or ""):
                _add(handle, entry)
        elif mode == "history":
            for entry in silo.history():
                _add(handle, entry)
        elif mode == "favorites":
            for entry in silo.favorites():
                _add(handle, entry)
        elif mode == "foryou":
            for entry in silo.recommendations():
                _add(handle, entry)
        elif mode == "calendar":
            for entry in silo.calendar_items(params.get("filter") or "all"):
                _add(handle, entry)
        elif mode == "watchlist":
            for entry in silo.watchlist():
                _add(handle, entry)
    except silo.SiloError as err:
        xbmcgui.Dialog().notification("Lumen", str(err), xbmcgui.NOTIFICATION_WARNING, 5000)
    xbmcplugin.endOfDirectory(handle)


if __name__ == "__main__":
    run(sys.argv)
