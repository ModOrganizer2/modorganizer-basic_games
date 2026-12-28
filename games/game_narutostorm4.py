"""MO2 game definition for NARUTO SHIPPUDEN: Ultimate Ninja STORM 4.

Uses the same loose-file layout as Storm Connections (``data_win32`` virtual
Data root, ``data/launch`` for CPK archives) and a separate ``NS4`` short name
so game-specific plugins can distinguish the two titles.
"""

import os
from pathlib import Path

from PyQt6.QtCore import QDir

import mobase

from ..basic_features import BasicLocalSavegames
from ..basic_game import BasicGame

BINARY = "NSUNS4.exe"
STEAM_ID = "829380"
RUNE_SAVES = Path("C:/Users/Public/Documents/Steam/RUNE/829380/remote")
GAME_DIR_NAMES = (
    "NARUTO SHIPPUDEN Ultimate Ninja STORM 4",
    "NARUTO SHIPPUDEN: Ultimate Ninja STORM 4",
    "NARUTO X BORUTO Ultimate Ninja STORM 4",
    "NS4",
)


def _has_game_files(path: Path) -> bool:
    try:
        return (path / BINARY).is_file() and (path / "data" / "launch").is_dir()
    except OSError:
        return False


def detect_game_root() -> str:
    override = os.environ.get("NS4_GAME_ROOT", "").strip()
    if override and _has_game_files(Path(override)):
        return str(Path(override))

    candidates: list[Path] = []
    for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        for name in GAME_DIR_NAMES:
            candidates.append(Path(f"{letter}:/") / name)

    for base in (
        Path("C:/Program Files (x86)/Steam/steamapps/common"),
        Path("C:/Program Files/Steam/steamapps/common"),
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
        for p in userdata.iterdir():
            remote = p / STEAM_ID / "remote"
            if remote.is_dir():
                return QDir(str(remote))
    except OSError:
        pass
    return QDir(str(RUNE_SAVES))


class NS4ModDataChecker(mobase.ModDataChecker):
    """Accept any non-empty mod so Root Builder does not invalidate loose mods."""

    def dataLooksValid(self, filetree: mobase.IFileTree):
        for entry in filetree:
            if entry.name().lower() == "meta.ini":
                continue
            return mobase.ModDataChecker.VALID
        return mobase.ModDataChecker.INVALID

    def fix(self, filetree: mobase.IFileTree) -> mobase.IFileTree:
        return filetree


class NS4Game(BasicGame):
    Name = "NARUTO Ultimate Ninja STORM 4 Support"
    Author = "headoffundefined58-arch"
    Version = "1.0.0"

    GameName = "NARUTO SHIPPUDEN: Ultimate Ninja STORM 4"
    GameShortName = "NS4"
    GameNexusName = "Naruto Shippuden Ultimate Ninja Storm 4"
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
        organizer.gameFeatures().registerFeature(self, NS4ModDataChecker(), 1000, True)
        self._register_feature(BasicLocalSavegames(self))
        return True
