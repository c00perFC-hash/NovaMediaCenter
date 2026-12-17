import contextlib
import hashlib
import io
import json
import re
from pathlib import Path
import sys
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch
from zipfile import ZipFile

from scripts import build_release

ROOT = build_release.ROOT
sys.path.insert(0, str(build_release.SOURCES[build_release.INSTALLER]))
from resources.nova.state import Profile


class ProfileTests(unittest.TestCase):
    def test_round_trip_and_removed_addon(self):
        with tempfile.TemporaryDirectory() as folder:
            profile = Profile(folder, ["ard", "radio"])
            profile.apply({"version": "1.0.0", "addons": ["ard", "removed"], "german": True})
            snapshot = profile.backup("resource.language.en_gb")
            profile.apply(None)
            self.assertIsNone(profile.current())
            language, saved = profile.load_backup(snapshot)
            profile.apply(saved)
            self.assertEqual(language, "resource.language.en_gb")
            self.assertEqual(profile.current()["addons"], ["ard"])

    def test_damaged_profile_can_be_backed_up_before_repair(self):
        with tempfile.TemporaryDirectory() as folder:
            profile = Profile(folder, [])
            profile.selection.write_text("{", encoding="utf-8")
            backup = profile.backup("resource.language.de_de")
            self.assertEqual(json.loads(backup.read_bytes())["build_raw"], "{")
            with self.assertRaises(ValueError):
                profile.load_backup(backup)

    def test_restore_rejects_non_language_setting(self):
        with tempfile.TemporaryDirectory() as folder:
            profile = Profile(folder, [])
            path = Path(folder) / "backup.json"
            path.write_text('{"schema":1,"language":"arbitrary","build_raw":null}')
            with self.assertRaises(ValueError):
                profile.load_backup(path)


class InstallerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import importlib.util
        addon = build_release.SOURCES[build_release.INSTALLER]
        stubs = {name: ModuleType(name) for name in ("xbmc", "xbmcaddon", "xbmcgui", "xbmcvfs")}
        stubs["xbmcgui"].WindowXMLDialog = object
        spec = importlib.util.spec_from_file_location("resources.nova.app_test", addon / "resources/nova/app.py")
        cls.app = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, stubs):
            spec.loader.exec_module(cls.app)

    def test_optional_failure_does_not_skip_other_addons(self):
        app = self.app
        with tempfile.TemporaryDirectory() as folder:
            installer = object.__new__(app.Installer)
            installer.profile = Profile(folder, ["ard", "radio"])
            installer.version = "1.0.0"
            installer.catalog = [
                {"key": "ard", "id": "plugin.ard", "label": "ARD"},
                {"key": "radio", "id": "plugin.radio", "label": "Radio"},
            ]
            installer.language = lambda: "resource.language.en_gb"
            installer.log = SimpleNamespace(info=lambda *args: None, warning=lambda *args: None)
            attempts, messages = [], []
            installer.message = messages.append

            def install(addon_id):
                attempts.append(addon_id)
                return addon_id != "plugin.ard"

            installer.ensure_addon = install
            def settings(method, setting):
                self.assertEqual(method, "Settings.GetSettingValue")
                return {"value": "skin.estuary" if setting == "lookandfeel.skin"
                        else "resource.language.en_gb"}

            with patch.object(app, "rpc", side_effect=settings), patch.object(
                app.xbmcvfs, "translatePath", return_value=folder, create=True
            ):
                installer.apply_build(["ard", "radio"], False, "test")
            self.assertEqual(attempts, ["plugin.ard", "plugin.radio"])
            self.assertIn("Offen: ARD", messages[0])
            self.assertEqual(len(list(installer.profile.backups.glob("*.json"))), 1)
            self.assertEqual(installer.profile.current()["addons"], ["ard", "radio"])

    def test_omega_platform_gate(self):
        app = self.app
        installer = object.__new__(app.Installer)
        installer.config = {"kodi_major": 21}
        messages = []
        installer.message = messages.append
        cases = [
            ("Windows", 21, True, "Windows"),
            ("Android", 21, True, "Android / Fire OS"),
            ("Windows", 20, False, "benötigt Kodi 21"),
            ("Linux", 21, False, "Nicht unterstütztes Betriebssystem"),
        ]
        for platform, major, allowed, label in cases:
            with self.subTest(platform=platform, major=major), patch.object(
                app, "rpc", return_value={"version": {"major": major, "minor": 0}}
            ), patch.object(
                app.xbmc, "getCondVisibility",
                side_effect=lambda condition: condition == f"System.Platform.{platform}", create=True
            ), patch.object(app.xbmc, "getSkinDir", return_value="skin.estuary", create=True):
                self.assertIs(installer.compatible(explain=True), allowed)
                self.assertIn(label, messages[-1])

    def test_video_addons_opens_native_video_sources(self):
        app = self.app
        installer = object.__new__(app.Installer)
        with patch.object(app.xbmc, "executebuiltin", create=True) as command:
            installer.navigate("video_addons")
        command.assert_called_once_with("ActivateWindow(Videos,addons://sources/video/,return)")

    def test_third_party_origin_blocks_automatic_install(self):
        app = self.app
        installer = object.__new__(app.Installer)
        installer.log = SimpleNamespace(warning=lambda *args: None)
        with patch.object(app, "installed", return_value=False), patch.object(
            app, "rpc", return_value={"addons": [{"addonid": app.OFFICIAL}, {"addonid": "repository.other"}]}
        ), patch.object(app.xbmc, "executebuiltin", create=True) as command:
            self.assertFalse(installer.ensure_addon("plugin.ard"))
            command.assert_not_called()


class PersonalSourcesTests(unittest.TestCase):
    def test_independent_persisted_choices_direct_launch_and_missing_fallback(self):
        from resources.nova.personal import PersonalSources
        with tempfile.TemporaryDirectory() as folder:
            source = PersonalSources(Path(folder) / "sources.json")
            calls, notices = [], []
            kodi = SimpleNamespace(executebuiltin=lambda command, wait: calls.append(command))
            indexes = iter([1, 2])
            dialog = SimpleNamespace(select=lambda *args, **kwargs: next(indexes),
                                     notification=lambda title, message: notices.append(message))
            entries = {"plugin.video.Alpha": ("Alpha", "xbmc.python.pluginsource"),
                       "script.video.beta": ("Beta", "xbmc.python.script")}
            source.configure("movies", dialog, entries)
            source.configure("series", dialog, entries)
            source = PersonalSources(source.path)
            self.assertEqual(source.current(), {"movies": "plugin.video.Alpha", "series": "script.video.beta"})
            source.open("movies", kodi, dialog, entries)
            source.open("series", kodi, dialog, entries)
            self.assertEqual(calls, ["ActivateWindow(Videos,plugin://plugin.video.Alpha/,return)",
                                     "RunAddon(script.video.beta)"])
            self.assertEqual(notices, [])
            source.open("series", kodi, dialog, {})
            self.assertIn("videodb://tvshows/titles/", calls[-2])
            self.assertEqual(calls[-1], "Container.SetViewMode(51)")
            self.assertEqual(len(notices), 1)

    def test_video_discovery_uses_enabled_video_extensions(self):
        from resources.nova.personal import video_entries
        def rpc(method, **params):
            self.assertEqual(method, "Addons.GetAddons")
            self.assertEqual(params, {"installed": True, "enabled": True,
                                      "content": "video", "properties": ["name"]})
            return {"addons": [{"addonid": "plugin.video.Alpha", "name": "Test",
                                "type": "xbmc.python.pluginsource"},
                               {"addonid": "script.other", "type": "xbmc.python.script"}]}
        self.assertEqual(video_entries(rpc), {"plugin.video.Alpha": ("Test", "xbmc.python.pluginsource"),
                                              "script.other": ("script.other", "xbmc.python.script")})


class IntroTests(unittest.TestCase):
    def test_startup_is_once_disabled_is_respected_and_other_media_is_untouched(self):
        import importlib.util
        addon = build_release.SOURCES[build_release.INSTALLER]
        stubs = {name: ModuleType(name) for name in ("xbmc", "xbmcaddon", "xbmcgui", "xbmcvfs")}
        spec = importlib.util.spec_from_file_location("intro_under_test", addon / "resources/nova/intro.py")
        intro = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, stubs):
            spec.loader.exec_module(intro)
        properties = {}
        stubs["xbmcgui"].Window = lambda _: SimpleNamespace(
            getProperty=properties.get, setProperty=lambda k, v: properties.update({k: v}))
        stubs["xbmc"].getSkinDir = lambda: intro.SKIN_ID
        stubs["xbmc"].getCondVisibility = lambda label: label.endswith(f"({intro.DISABLED})")
        with patch.object(stubs["xbmc"], "Player", create=True) as player:
            self.assertFalse(intro.play(startup=True))
            stubs["xbmc"].getCondVisibility = lambda _: False
            self.assertFalse(intro.play(startup=True))
            player.assert_not_called()
            stubs["xbmcaddon"].Addon = lambda _: SimpleNamespace(getAddonInfo=lambda _: "/skin")
            stubs["xbmcvfs"].translatePath = lambda path: path
            stubs["xbmc"].Monitor = lambda: SimpleNamespace()
            player.return_value.isPlaying.return_value = True
            self.assertFalse(intro.play())
            player.return_value.play.assert_not_called()
            player.return_value.stop.assert_not_called()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "intro.mp4"
            self.assertFalse(intro.valid_intro(path))
            path.write_bytes(b"video")
            path.with_suffix(".sha256").write_text(hashlib.sha256(b"video").hexdigest())
            self.assertTrue(intro.valid_intro(path))
            path.write_bytes(b"corrupt")
            self.assertFalse(intro.valid_intro(path))


class BundleTests(unittest.TestCase):
    def test_platform_uses_kodi_process_bitness(self):
        from resources.nova.edition import architecture
        self.assertEqual(architecture("Android / Fire OS", "aarch64", 32), "android-armv7")
        self.assertEqual(architecture("Android / Fire OS", "aarch64", 64), "android-arm64")
        self.assertEqual(architecture("Windows", "AMD64", 64), "windows-x64")
        self.assertIsNone(architecture("Windows", "AMD64", 32))

    def test_zip_path_traversal_and_rollback(self):
        from resources.nova.bundle import Placement, package_members
        for path in ("skin.novamedia/../escaped", "skin.novamedia/C:/escape",
                     "skin.novamedia/NUL.txt", "foreign/addon.xml"):
            with self.subTest(path=path):
                data = io.BytesIO()
                with ZipFile(data, "w") as archive:
                    archive.writestr(path, b"x")
                with ZipFile(data) as archive, self.assertRaises(ValueError):
                    package_members(archive, "skin.novamedia")

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            addons, stage = root / "addons", root / "stage"
            for parent, value in ((addons, "old"), (stage, "new")):
                target = parent / "skin.novamedia"
                target.mkdir(parents=True)
                (target / "NOVA-ORIGIN.txt").write_text(value)
            transaction = Placement(addons, stage)
            self.assertTrue(transaction.put("skin.novamedia", repair=True))
            transaction.rollback()
            self.assertEqual((addons / "skin.novamedia/NOVA-ORIGIN.txt").read_text(), "old")


class ReleaseTests(unittest.TestCase):
    def test_release_structure_hashes_and_reproducibility(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            first, second = Path(folder) / "first", Path(folder) / "second"
            build_release.build(first)
            build_release.build(second)
            for path in first.rglob("*"):
                if path.is_file():
                    self.assertEqual(path.read_bytes(), (second / path.relative_to(first)).read_bytes())
            manifest = json.loads((first / "version.json").read_bytes())
            self.assertEqual({package["id"] for package in manifest["packages"]}, set(build_release.SOURCES))
            repository = next(item for item in manifest["packages"]
                              if item["id"] == build_release.REPO)
            root_zip = Path(repository["bootstrap_url"]).name
            self.assertEqual((first / root_zip).read_bytes(), (first / repository["path"]).read_bytes())
            # Kodi Omega's HTTP directory expects a quoted href and matching filename label.
            page = (first / "index.html").read_text(encoding="utf-8")
            links = [match for line in page.splitlines() for match in
                     re.findall(r'<a href="([^"]*)"[^>]*>\s*(.*?)\s*</a>(.+?)(?=<a|</tr|$)', line)]
            self.assertIn((root_zip, root_zip), [(link, label) for link, label, _ in links])

            for package in manifest["packages"]:
                path = first / package["path"]
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), package["sha256"])
                with ZipFile(path) as archive:
                    self.assertIn(package["id"] + "/addon.xml", archive.namelist())
                    root = ET.fromstring(archive.read(package["id"] + "/addon.xml"))
                    platform = root.findtext("./extension[@point='xbmc.addon.metadata']/platform")
                    expected = {"windows", "android"} if package["id"] != build_release.REPO else {"all"}
                    self.assertEqual(set(platform.split()), expected)
                    if package["id"] == build_release.SKIN:
                        for stem in ("dirk-intro", "dirk-intro-silent"):
                            entry = f"{package['id']}/media/nova/{stem}"
                            digest = hashlib.sha256(archive.read(entry + ".mp4")).hexdigest()
                            self.assertEqual(digest, archive.read(entry + ".sha256").decode().strip())
            installer = first / next(
                item["path"] for item in manifest["packages"] if item["id"] == build_release.INSTALLER
            )
            with ZipFile(installer) as archive:
                files = archive.namelist()
                self.assertTrue(any(name.endswith("/nova/app.py") for name in files))
                packaged = json.loads(archive.read(build_release.INSTALLER + "/resources/build/bundle.lock.json"))
                self.assertTrue(any(item["id"] == "skin.novamedia" for item in packaged["packages"]))
                self.assertGreaterEqual(len(packaged["packages"]), 10)
            bundle = manifest["bundle"]
            self.assertEqual((first / bundle["path"]).read_bytes(), installer.read_bytes())
            self.assertFalse(any("private" in path.name.casefold() for path in first.rglob("*")))
            feed = (first / "addons/addons.xml").read_bytes()
            self.assertEqual(hashlib.md5(feed, usedforsecurity=False).hexdigest(),
                             (first / "addons/addons.xml.md5").read_text().strip())
            for line in (first / "SHA256SUMS.txt").read_text().splitlines():
                expected, name = line.split("  ", 1)
                self.assertEqual(hashlib.sha256((first / name).read_bytes()).hexdigest(), expected)
