"""MO2 game definition for NARUTO X BORUTO Ultimate Ninja STORM CONNECTIONS.

Unlike Bethesda titles, this game has no ``Data`` folder: loose mods live under
``<game>/data_win32`` and CPK archives under ``<game>/data/launch``.  The
community mod loader is not always Steam-backed (RUNE builds exist), so the
game path is also auto-detected from common install locations.
"""

import os
from pathlib import Path

from PyQt6.QtCore import QDir

import mobase

from ..basic_features import BasicLocalSavegames
from ..basic_game import BasicGame

BINARY = "NSUNSC.exe"
STEAM_ID = "1020790"
RUNE_SAVES = Path("C:/Users/Public/Documents/Steam/RUNE/1020790/remote")
GAME_DIR_NAMES = (
    "NARUTO X BORUTO",
    "NARUTO X BORUTO Ultimate Ninja STORM CONNECTIONS",
    "NARUTO X BORUTO ULTIMATE NINJA STORM CONNECTIONS",
)


def _has_game_files(path: Path) -> bool:
    try:
        return (path / BINARY).is_file() and (path / "data" / "launch").is_dir()
    except OSError:
        return False


def detect_game_root() -> str:
    override = os.environ.get("NXB_GAME_ROOT", "").strip()
    if override and _has_game_files(Path(override)):
        return str(Path(override))

    candidates: list[Path] = []
    for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        for name in GAME_DIR_NAMES:
            candidates.append(Path(f"{letter}:/") / name)

    for base in (
        Path("C:/Program Files (x86)/Steam/steamapps/common"),
        Path("C:/Program Files/Steam/steamapps/common"),
        Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)")),
    ):
        for name in GAME_DIR_NAMES:
            candidates.append(base / name)

    for c in candidates:
        if _has_game_files(c):
            return str(c)
    return ""


def detect_saves_directory() -> QDir:
    if RUNE_SAVES.is_dir():
        return QDir(str(RUNE_SAVES))

    userdata = (
        Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)"))
        / "Steam"
        / "userdata"
    )
    try:
        for user in userdata.iterdir():
            remote = user / STEAM_ID / "remote"
            if remote.is_dir():
                return QDir(str(remote))
    except OSError:
        pass
    return QDir(str(RUNE_SAVES))


class NXBModDataChecker(mobase.ModDataChecker):
    """Accept any non-empty mod so Root Builder does not invalidate loose mods."""

    def dataLooksValid(self, filetree: mobase.IFileTree):
        for entry in filetree:
            if entry.name().lower() == "meta.ini":
                continue
            return mobase.ModDataChecker.VALID
        return mobase.ModDataChecker.INVALID

    def fix(self, filetree: mobase.IFileTree) -> mobase.IFileTree:
        return filetree


class NXBStormConnectionsGame(BasicGame):
    Name = "NARUTO X BORUTO Ultimate Ninja STORM CONNECTIONS Support"
    Author = "headoffundefined58-arch"
    Version = "2.0.0"

    GameName = "NARUTO X BORUTO Ultimate Ninja STORM CONNECTIONS"
    GameShortName = "NSC"
    GameNexusName = "NARUTO X BORUTO Ultimate Ninja STORM CONNECTIONS"
    GameSteamId = STEAM_ID
    GameBinary = BINARY
    GameDataPath = "data_win32"
    GameSavesDirectory = str(RUNE_SAVES)
    GameSaveExtension = "s"

    def looksValid(self, directory: QDir) -> bool:
        return _has_game_files(Path(directory.absolutePath()))

    def isInstalled(self) -> bool:
        if not self._gamePath:
            root = detect_game_root()
            if root:
                self.setGamePath(root)
        return bool(self._gamePath)

    def gameDirectory(self) -> QDir:
        if not self._gamePath:
            root = detect_game_root()
            if root:
                self.setGamePath(root)
        return super().gameDirectory()

    def savesDirectory(self) -> QDir:
        return detect_saves_directory()

    def init(self, organizer: mobase.IOrganizer) -> bool:
        super().init(organizer)
        organizer.gameFeatures().registerFeature(self, NXBModDataChecker(), 1000, True)
        self._register_feature(BasicLocalSavegames(self))
        return True
