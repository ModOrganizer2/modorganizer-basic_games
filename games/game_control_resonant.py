from __future__ import annotations

from PyQt6.QtCore import QFileInfo

import mobase

from ..basic_game import BasicGame


class ControlGame(BasicGame):
    Name = "Control Resonant Support Plugin"
    Author = "daescha"
    Version = "1.0.0"

    GameName = "Control Resonant"
    GameShortName = "controlresonant"
    GameNexusId = 10317
    GameSteamId = 3669870
    GameBinary = "CONTROLResonant.exe"
    GameDataPath = ""

    def executables(self):
        return [
            mobase.ExecutableInfo(
                "CONTROL Resonant",
                QFileInfo(
                    self.gameDirectory(),
                    self.binaryName(),
                ),
            ),
        ]

    def executableForcedLoads(self) -> list[mobase.ExecutableForcedLoadSetting]:
        try:
            efls = super().executableForcedLoads()
        except AttributeError:
            efls = []

        libraries = [
            "winmm.dll",
            "version.dll",
            "dinput8.dll",
            "dxgi.dll",
            "iphlpapi.dll",
            "xinput1_4.dll",
        ]
        efls.extend(
            mobase.ExecutableForcedLoadSetting(
                exe.binary().fileName(), lib
            ).withEnabled(True)
            for lib in libraries
            for exe in self.executables()
        )
        return efls
