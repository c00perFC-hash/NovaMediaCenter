"""Play the short local Dirk Edition intro without taking over other media."""
import hashlib
import os
from pathlib import Path
import time

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs


SKIN_ID = "skin.novamedia"
DISABLED = "NovaIntroDisabled"
SILENT = "NovaIntroSilent"
HIDE_GREETING = "NovaHideGreeting"
SESSION = "Nova.IntroStarted"


def skin_setting(name):
    return xbmc.getCondVisibility(f"Skin.HasSetting({name})")


def toggle(name):
    xbmc.executebuiltin(f"Skin.ToggleSetting({name})", True)


def valid_intro(path):
    video = Path(path)
    try:
        expected = video.with_suffix(".sha256").read_text(encoding="ascii").strip()
        digest = hashlib.sha256()
        with video.open("rb") as stream:
            for block in iter(lambda: stream.read(256 * 1024), b""):
                digest.update(block)
        return digest.hexdigest() == expected
    except (OSError, UnicodeError):
        return False


def play(startup=False):
    if xbmc.getSkinDir() != SKIN_ID:
        return False
    home = xbmcgui.Window(10000)
    if startup:
        if home.getProperty(SESSION):
            return False
        home.setProperty(SESSION, "1")
        if skin_setting(DISABLED):
            return False

    filename = "dirk-intro-silent.mp4" if skin_setting(SILENT) else "dirk-intro.mp4"
    skin_path = xbmcaddon.Addon(SKIN_ID).getAddonInfo("path")
    path = os.path.normpath(xbmcvfs.translatePath(f"{skin_path}/media/nova/{filename}"))
    player = xbmc.Player()
    monitor = xbmc.Monitor()
    if player.isPlaying() or not valid_intro(path) or monitor.abortRequested():
        return False

    player.play(path)
    deadline = time.monotonic() + 16
    started = False
    fullscreen = False
    try:
        while time.monotonic() < deadline and not monitor.waitForAbort(0.10):
            if not player.isPlaying():
                if started or time.monotonic() > deadline - 12:
                    break
                continue
            if os.path.normcase(os.path.normpath(player.getPlayingFile())) != os.path.normcase(path):
                return False
            started = True
            if xbmc.getCondVisibility("Window.IsActive(FullscreenVideo)"):
                fullscreen = True
            elif fullscreen:
                break
    except RuntimeError as error:
        xbmc.log(f"Nova Intro: Wiedergabe beendet ({error})", xbmc.LOGDEBUG)
    if monitor.abortRequested():
        return started
    if player.isPlaying():
        try:
            if os.path.normcase(os.path.normpath(player.getPlayingFile())) != os.path.normcase(path):
                return False
            player.stop()
        except RuntimeError:
            pass
    xbmc.executebuiltin("ActivateWindow(Home)", True)
    return started
