"""Tests for the About dialog."""

from __future__ import annotations

import platform

import PySide6
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from pbnightingale import __version__
from pbnightingale.core.gpg_backend import GPGBackendError, default_backend
from pbnightingale.resources import path as _resource
from pbnightingale.ui import about_dialog as about_dialog_module
from pbnightingale.ui.about_dialog import AboutDialog


def test_shows_version_and_license(qtbot):
    dialog = AboutDialog()
    qtbot.addWidget(dialog)

    assert dialog.windowTitle() == "About PBNightingale"
    assert dialog._ui.lblVersion.text() == __version__
    assert dialog._ui.lblLicense.text() == "GPLv3"


def test_shows_python_and_pyside_versions(qtbot):
    dialog = AboutDialog()
    qtbot.addWidget(dialog)

    assert dialog._ui.lblPythonVersion.text() == platform.python_version()
    assert dialog._ui.lblPySideVersion.text() == PySide6.__version__


def test_shows_the_gpg_version(qtbot):
    dialog = AboutDialog()
    qtbot.addWidget(dialog)

    expected = ".".join(str(n) for n in default_backend().version)
    assert dialog._ui.lblGpgVersion.text() == expected


def test_gpg_version_is_unknown_when_gpg_is_missing(qtbot, monkeypatch):
    def _raise():
        raise GPGBackendError("gpg not found")

    monkeypatch.setattr(about_dialog_module, "default_backend", _raise)
    dialog = AboutDialog()
    qtbot.addWidget(dialog)

    assert dialog._ui.lblGpgVersion.text() == "unknown"


def test_gpg_version_is_unknown_when_it_cannot_be_determined(qtbot, monkeypatch):
    class _FakeBackend:
        version = None

    monkeypatch.setattr(about_dialog_module, "default_backend", _FakeBackend)
    dialog = AboutDialog()
    qtbot.addWidget(dialog)

    assert dialog._ui.lblGpgVersion.text() == "unknown"


def test_shows_the_application_icon_when_set(qtbot):
    previous = QApplication.windowIcon()
    QApplication.setWindowIcon(QIcon(_resource("pbnightingale.png")))
    try:
        dialog = AboutDialog()
        qtbot.addWidget(dialog)

        assert not dialog._ui.lblIcon.pixmap().isNull()
    finally:
        QApplication.setWindowIcon(previous)


def test_no_icon_pixmap_when_application_has_none(qtbot):
    previous = QApplication.windowIcon()
    QApplication.setWindowIcon(QIcon())
    try:
        dialog = AboutDialog()
        qtbot.addWidget(dialog)

        assert dialog._ui.lblIcon.pixmap().isNull()
    finally:
        QApplication.setWindowIcon(previous)
