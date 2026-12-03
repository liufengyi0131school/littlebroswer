import re
import sys
from urllib.parse import quote_plus

from PySide6.QtCore import QLocale, QSettings, QUrl, Qt
from PySide6.QtGui import QAction, QActionGroup, QKeySequence
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QLineEdit,
    QMenu,
    QMainWindow,
    QMessageBox,
    QTabWidget,
    QToolButton,
    QToolBar,
)
from PySide6.QtWebEngineCore import (
    QWebEngineExtensionInfo,
    QWebEnginePage,
    QWebEngineProfile,
)
from PySide6.QtWebEngineWidgets import QWebEngineView


TRANSLATIONS = {
    "en": {
        "home": "Start page",
        "profile_error": "Browser extensions require a persistent WebEngine profile.",
        "toolbar": "Browser navigation",
        "back": "Back",
        "forward": "Forward",
        "reload": "Reload",
        "home_button": "Home",
        "address_placeholder": "Search or enter address",
        "new_tab": "New tab",
        "extensions": "Extensions",
        "extensions_tooltip": "Manage Chrome/Edge extensions",
        "language": "Language",
        "language_tooltip": "Choose interface language",
        "system_language": "Follow system",
        "ready": "Ready",
        "loading": "Loading…",
        "load_complete": "Load complete",
        "load_failed": "Page failed to load",
        "browsing": "Browsing",
        "install_folder": "Install from folder…",
        "install_zip": "Install from ZIP…",
        "no_extensions": "No extensions installed",
        "enabled": "Enabled",
        "disabled": "Disabled",
        "uninstall": "Uninstall",
        "choose_folder": "Choose a Chrome/Edge extension folder",
        "choose_zip": "Choose a Chrome/Edge extension ZIP",
        "zip_files": "ZIP files (*.zip)",
        "install_failed": "Extension installation failed",
        "cannot_install": "Could not install this extension.",
        "installed": "Installed extension: {name}",
        "uninstall_title": "Uninstall extension",
        "uninstall_confirm": "Are you sure you want to uninstall “{name}”?",
        "yes": "Yes",
        "no": "No",
        "uninstall_failed": "Extension uninstall failed",
        "cannot_uninstall": "Could not uninstall this extension.",
        "uninstalled": "Uninstalled extension: {name}",
    },
    "de": {
        "home": "Startseite",
        "profile_error": "Browser-Erweiterungen benötigen ein dauerhaftes WebEngine-Profil.",
        "toolbar": "Browsernavigation",
        "back": "Zurück",
        "forward": "Vorwärts",
        "reload": "Neu laden",
        "home_button": "Startseite",
        "address_placeholder": "Suchen oder Adresse eingeben",
        "new_tab": "Neuer Tab",
        "extensions": "Erweiterungen",
        "extensions_tooltip": "Chrome-/Edge-Erweiterungen verwalten",
        "language": "Sprache",
        "language_tooltip": "Sprache der Benutzeroberfläche auswählen",
        "system_language": "Systemsprache",
        "ready": "Bereit",
        "loading": "Wird geladen…",
        "load_complete": "Laden abgeschlossen",
        "load_failed": "Seite konnte nicht geladen werden",
        "browsing": "Wird angezeigt",
        "install_folder": "Aus Ordner installieren…",
        "install_zip": "Aus ZIP installieren…",
        "no_extensions": "Keine Erweiterungen installiert",
        "enabled": "Aktiviert",
        "disabled": "Deaktiviert",
        "uninstall": "Deinstallieren",
        "choose_folder": "Chrome-/Edge-Erweiterungsordner auswählen",
        "choose_zip": "Chrome-/Edge-Erweiterungs-ZIP auswählen",
        "zip_files": "ZIP-Dateien (*.zip)",
        "install_failed": "Installation der Erweiterung fehlgeschlagen",
        "cannot_install": "Diese Erweiterung konnte nicht installiert werden.",
        "installed": "Erweiterung installiert: {name}",
        "uninstall_title": "Erweiterung deinstallieren",
        "uninstall_confirm": "Möchten Sie „{name}“ wirklich deinstallieren?",
        "yes": "Ja",
        "no": "Nein",
        "uninstall_failed": "Deinstallation der Erweiterung fehlgeschlagen",
        "cannot_uninstall": "Diese Erweiterung konnte nicht deinstalliert werden.",
        "uninstalled": "Erweiterung deinstalliert: {name}",
    },
    "zh": {
        "home": "起始页",
        "profile_error": "浏览器扩展需要使用持久化的 WebEngine 配置。",
        "toolbar": "浏览器导航",
        "back": "后退",
        "forward": "前进",
        "reload": "刷新",
        "home_button": "主页",
        "address_placeholder": "搜索或输入网址",
        "new_tab": "新建标签页",
        "extensions": "扩展",
        "extensions_tooltip": "管理 Chrome/Edge 扩展",
        "language": "语言",
        "language_tooltip": "选择界面语言",
        "system_language": "跟随系统",
        "ready": "准备就绪",
        "loading": "正在加载…",
        "load_complete": "加载完成",
        "load_failed": "页面加载失败",
        "browsing": "浏览中",
        "install_folder": "从文件夹安装…",
        "install_zip": "从 ZIP 安装…",
        "no_extensions": "尚未安装扩展",
        "enabled": "已启用",
        "disabled": "已停用",
        "uninstall": "卸载",
        "choose_folder": "选择 Chrome/Edge 扩展文件夹",
        "choose_zip": "选择 Chrome/Edge 扩展 ZIP",
        "zip_files": "ZIP 文件 (*.zip)",
        "install_failed": "扩展安装失败",
        "cannot_install": "无法安装该扩展。",
        "installed": "已安装扩展：{name}",
        "uninstall_title": "卸载扩展",
        "uninstall_confirm": "确定卸载“{name}”吗？",
        "yes": "是",
        "no": "否",
        "uninstall_failed": "扩展卸载失败",
        "cannot_uninstall": "无法卸载该扩展。",
        "uninstalled": "已卸载扩展：{name}",
    },
}


def detect_language() -> str:
    """Use German or Chinese when detected; English is the default."""
    language = QLocale.system().language()
    if language == QLocale.Language.German:
        return "de"
    if language == QLocale.Language.Chinese:
        return "zh"
    return "en"


def translate(language: str, key: str, **values: str) -> str:
    """Return a localized string, falling back to English."""
    template = TRANSLATIONS.get(language, TRANSLATIONS["en"]).get(
        key, TRANSLATIONS["en"][key]
    )
    return template.format(**values)


def home_html(language: str) -> str:
    html_language = {"en": "en", "de": "de", "zh": "zh-CN"}[language]
    return f"""
<!doctype html>
<html lang="{html_language}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      min-height: 100vh; margin: 0; display: grid; place-items: center;
      color: #20232a; font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
      background: radial-gradient(ellipse at 50% 35%, #e8efff, #fff 62%);
    }}
    main {{ width: min(600px, calc(100% - 48px)); margin-top: -35px; text-align: center; }}
    .mark {{
      width: 70px; height: 70px; display: grid; place-items: center; margin: 0 auto 21px;
      border-radius: 22px; color: #fff; font-size: 36px;
      background: linear-gradient(145deg, #72a5ff, #5268d8);
      box-shadow: 0 12px 26px #4f6fcd3b;
    }}
    h1 {{ margin: 0; font-size: 25px; font-weight: 600; }}
    p {{ margin: 10px 0 26px; color: #7a818c; font-size: 13px; }}
    nav {{ display: flex; justify-content: center; gap: 10px; flex-wrap: wrap; }}
    a {{
      padding: 9px 15px; border: 1px solid #e8eaf0; border-radius: 18px;
      color: #535b68; background: #fff; text-decoration: none; font-size: 12px;
    }}
    a:hover {{ border-color: #cbd8f2; background: #f7f9ff; }}
  </style>
</head>
<body>
  <main>
    <p>{translate(language, "home")}</p>
  </main>
</body>
</html>
"""


def normalize_address(value: str) -> QUrl | None:
    """Convert an address-bar entry to a URL, or a Google search URL."""
    text = value.strip()
    if not text:
        return None

    if re.match(r"^https?://", text, re.I):
        url = QUrl(text)
        if url.host():
            return url
    elif re.match(r"^(localhost|127(?:\.\d{1,3}){3})(:\d+)?(?:/|$)", text, re.I):
        return QUrl(f"http://{text}")
    elif not re.search(r"\s", text) and "." in text:
        return QUrl(f"https://{text}")

    return QUrl(f"https://www.google.com/search?q={quote_plus(text)}")


class BrowserPage(QWebEnginePage):
    def __init__(self, profile: QWebEngineProfile, parent, new_tab_callback):
        super().__init__(profile, parent)
        self._new_tab_callback = new_tab_callback

    def createWindow(self, window_type):
        return self._new_tab_callback()


class BrowserWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("LittleBrowser", "LittleBrowser")
        saved_language = self.settings.value("language", "system")
        self.language_preference = (
            saved_language
            if saved_language in ("system", "en", "de", "zh")
            else "system"
        )
        self.language = (
            detect_language()
            if self.language_preference == "system"
            else self.language_preference
        )
        self.setWindowTitle("Little Browser")
        self.resize(1280, 820)
        self.setMinimumSize(760, 520)
        self.setStyleSheet(
            """
            QMainWindow { background: #f5f6f8; }
            QToolBar {
                spacing: 7px; padding: 8px 12px; border: none;
                background: white;
            }
            QToolButton {
                min-width: 34px; min-height: 34px; border: none;
                border-radius: 17px; color: #343943; font-size: 18px;
            }
            QToolButton:hover { background: #e9ebef; }
            QToolButton:disabled { color: #b7bbc3; }
            QLineEdit {
                min-height: 34px; padding: 0 13px; border: 1px solid #e8eaf0;
                border-radius: 18px; background: #f4f5f7; color: #252a33;
                font-size: 13px;
            }
            QLineEdit:focus { border-color: #9ab8f5; background: white; }
            QTabWidget::pane { border: none; background: white; }
            QTabBar { background: #e9ebef; }
            QTabBar::tab {
                min-width: 120px; max-width: 220px; height: 32px;
                padding: 0 14px; border: none; border-top-left-radius: 8px;
                border-top-right-radius: 8px; color: #626873;
            }
            QTabBar::tab:selected { background: white; color: #20232a; }
            QStatusBar { background: white; color: #858b95; font-size: 11px; }
            """
        )

        self.profile = QWebEngineProfile("LittleBrowser", self)
        self.extension_manager = self.profile.extensionManager()
        if self.extension_manager is None:
            raise RuntimeError(self._t("profile_error"))
        self.extension_manager.installFinished.connect(self._extension_installed)
        self.extension_manager.uninstallFinished.connect(self._extension_uninstalled)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.currentChanged.connect(self._sync_navigation)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.setCentralWidget(self.tabs)

        self.toolbar = QToolBar(self._t("toolbar"))
        self.toolbar.setMovable(False)
        self.addToolBar(self.toolbar)

        self.back_action = self._add_action(self.toolbar, "‹", self._t("back"), self.go_back)
        self.forward_action = self._add_action(self.toolbar, "›", self._t("forward"), self.go_forward)
        self.reload_action = self._add_action(
            self.toolbar, "↻", self._t("reload"), self.reload_page
        )
        self.home_action = self._add_action(
            self.toolbar, "⌂", self._t("home_button"), self.go_home
        )
        self.address_bar = QLineEdit()
        self.address_bar.setPlaceholderText(self._t("address_placeholder"))
        self.address_bar.setClearButtonEnabled(True)
        self.address_bar.returnPressed.connect(self.navigate)
        self.toolbar.addWidget(self.address_bar)

        self.new_tab_action = self._add_action(
            self.toolbar, "+", self._t("new_tab"), lambda: self.new_tab()
        )
        self.extensions_menu = QMenu(self)
        self.extensions_menu.aboutToShow.connect(self._refresh_extensions_menu)
        self.extensions_button = QToolButton()
        self.extensions_button.setText(self._t("extensions"))
        self.extensions_button.setToolTip(self._t("extensions_tooltip"))
        self.extensions_button.setMenu(self.extensions_menu)
        self.extensions_button.setPopupMode(
            QToolButton.ToolButtonPopupMode.InstantPopup
        )
        self.toolbar.addWidget(self.extensions_button)
        self.language_menu = QMenu(self)
        self.language_button = QToolButton()
        self.language_button.setText(self._t("language"))
        self.language_button.setToolTip(self._t("language_tooltip"))
        self.language_button.setMenu(self.language_menu)
        self.language_button.setPopupMode(
            QToolButton.ToolButtonPopupMode.InstantPopup
        )
        self.toolbar.addWidget(self.language_button)
        self._refresh_language_menu()
        self.statusBar().showMessage(self._t("ready"))
        self._install_shortcuts()
        self.new_tab()

    @staticmethod
    def _add_action(toolbar: QToolBar, text: str, tooltip: str, callback) -> QAction:
        action = QAction(text, toolbar)
        action.setToolTip(tooltip)
        action.triggered.connect(callback)
        toolbar.addAction(action)
        return action

    def _t(self, key: str, **values: str) -> str:
        return translate(self.language, key, **values)

    def _refresh_language_menu(self):
        self.language_menu.clear()
        group = QActionGroup(self.language_menu)
        group.setExclusive(True)
        choices = (
            ("system", self._t("system_language")),
            ("en", "English"),
            ("de", "Deutsch"),
            ("zh", "中文"),
        )
        for value, label in choices:
            action = self.language_menu.addAction(label)
            action.setCheckable(True)
            action.setChecked(value == self.language_preference)
            group.addAction(action)
            action.triggered.connect(
                lambda checked=False, selected=value: self.set_language(selected)
            )

    def set_language(self, preference: str):
        if preference not in ("system", "en", "de", "zh"):
            return
        self.language_preference = preference
        self.settings.setValue("language", preference)
        self.language = (
            detect_language() if preference == "system" else preference
        )
        self._retranslate_ui()

    def _retranslate_ui(self):
        self.toolbar.setWindowTitle(self._t("toolbar"))
        self.back_action.setToolTip(self._t("back"))
        self.forward_action.setToolTip(self._t("forward"))
        self.reload_action.setToolTip(self._t("reload"))
        self.home_action.setToolTip(self._t("home_button"))
        self.new_tab_action.setToolTip(self._t("new_tab"))
        self.address_bar.setPlaceholderText(self._t("address_placeholder"))
        self.extensions_button.setText(self._t("extensions"))
        self.extensions_button.setToolTip(self._t("extensions_tooltip"))
        self.language_button.setText(self._t("language"))
        self.language_button.setToolTip(self._t("language_tooltip"))
        self._refresh_language_menu()
        self._refresh_extensions_menu()

        for index in range(self.tabs.count()):
            page = self.tabs.widget(index).page()
            if page.url().scheme() == "about":
                page.setHtml(home_html(self.language))
                self.tabs.setTabText(index, self._t("new_tab"))
            elif not page.title():
                self.tabs.setTabText(index, self._t("new_tab"))
        self._sync_navigation()

    def _install_shortcuts(self):
        shortcuts = (
            ("Ctrl+L", self.focus_address),
            ("Ctrl+T", self.new_tab),
            ("Ctrl+W", self.close_current_tab),
            ("Ctrl+R", self.reload_page),
            ("Alt+Left", self.go_back),
            ("Alt+Right", self.go_forward),
        )
        for key, callback in shortcuts:
            action = QAction(self)
            action.setShortcut(QKeySequence(key))
            action.triggered.connect(lambda _checked=False, callback=callback: callback())
            self.addAction(action)

    def new_tab(self, url: QUrl | None = None) -> QWebEnginePage:
        view = QWebEngineView()
        page = BrowserPage(self.profile, view, self._create_popup_tab)
        view.setPage(page)

        index = self.tabs.addTab(view, self._t("new_tab"))
        self.tabs.setCurrentIndex(index)
        page.titleChanged.connect(lambda title, page=page: self._update_title(page, title))
        page.urlChanged.connect(lambda changed_url, page=page: self._update_url(page, changed_url))
        view.loadStarted.connect(
            lambda page=page: self._update_status(page, self._t("loading"))
        )
        view.loadFinished.connect(lambda ok, page=page: self._load_finished(page, ok))

        if url is None:
            view.setHtml(home_html(self.language))
        else:
            view.setUrl(url)
        return page

    def _create_popup_tab(self) -> QWebEnginePage:
        return self.new_tab()

    def _refresh_extensions_menu(self):
        self.extensions_menu.clear()
        self.extensions_menu.addAction(
            self._t("install_folder"), self.install_extension_folder
        )
        self.extensions_menu.addAction(
            self._t("install_zip"), self.install_extension_zip
        )
        self.extensions_menu.addSeparator()

        extensions = sorted(
            (
                extension
                for extension in self.extension_manager.extensions()
                if extension.isInstalled()
            ),
            key=lambda extension: extension.name().casefold(),
        )
        if not extensions:
            self.extensions_menu.addAction(self._t("no_extensions")).setEnabled(False)
            return

        for extension in extensions:
            name = extension.name() or extension.id()
            extension_menu = self.extensions_menu.addMenu(name)
            toggle_action = extension_menu.addAction(
                self._t("enabled") if extension.isEnabled() else self._t("disabled")
            )
            toggle_action.setCheckable(True)
            toggle_action.setChecked(extension.isEnabled())
            toggle_action.toggled.connect(
                lambda enabled, item=extension: self.extension_manager.setExtensionEnabled(
                    item, enabled
                )
            )
            if extension.isInstalled():
                extension_menu.addAction(
                    self._t("uninstall"),
                    lambda checked=False, item=extension: self.uninstall_extension(item),
                )

    def install_extension_folder(self):
        path = QFileDialog.getExistingDirectory(self, self._t("choose_folder"))
        if path:
            self.extension_manager.installExtension(path)

    def install_extension_zip(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            self._t("choose_zip"),
            "",
            self._t("zip_files"),
        )
        if path:
            self.extension_manager.installExtension(path)

    def _extension_installed(self, extension: QWebEngineExtensionInfo):
        if not extension.isInstalled():
            QMessageBox.warning(
                self,
                self._t("install_failed"),
                extension.error() or self._t("cannot_install"),
            )
            return

        self.extension_manager.setExtensionEnabled(extension, True)
        self.statusBar().showMessage(
            self._t("installed", name=extension.name()), 5000
        )
        self._refresh_extensions_menu()

    def uninstall_extension(self, extension: QWebEngineExtensionInfo):
        dialog = QMessageBox(
            QMessageBox.Icon.Question,
            self._t("uninstall_title"),
            self._t("uninstall_confirm", name=extension.name()),
            parent=self,
        )
        yes_button = dialog.addButton(
            self._t("yes"), QMessageBox.ButtonRole.YesRole
        )
        no_button = dialog.addButton(
            self._t("no"), QMessageBox.ButtonRole.NoRole
        )
        dialog.setDefaultButton(no_button)
        dialog.exec()
        if dialog.clickedButton() == yes_button:
            self.extension_manager.uninstallExtension(extension)

    def _extension_uninstalled(self, extension: QWebEngineExtensionInfo):
        if extension.isInstalled():
            QMessageBox.warning(
                self,
                self._t("uninstall_failed"),
                extension.error() or self._t("cannot_uninstall"),
            )
            return

        self.statusBar().showMessage(
            self._t("uninstalled", name=extension.name()), 5000
        )
        self._refresh_extensions_menu()

    def close_tab(self, index: int):
        widget = self.tabs.widget(index)
        self.tabs.removeTab(index)
        widget.deleteLater()
        if self.tabs.count() == 0:
            self.new_tab()

    def close_current_tab(self):
        self.close_tab(self.tabs.currentIndex())

    def _update_title(self, page: QWebEnginePage, title: str):
        index = self._tab_index(page)
        if index >= 0:
            self.tabs.setTabText(index, title or self._t("new_tab"))
        if page is self.current_page():
            self.setWindowTitle(f"{title or self._t('new_tab')} - Little Browser")

    def _update_url(self, page: QWebEnginePage, url: QUrl):
        if page is self.current_page():
            self.address_bar.setText(url.toString() if url.scheme() != "about" else "")
            self._update_navigation_buttons()

    def _update_status(self, page: QWebEnginePage, message: str):
        if page is self.current_page():
            self.statusBar().showMessage(message)

    def _load_finished(self, page: QWebEnginePage, ok: bool):
        if page is self.current_page():
            self.statusBar().showMessage(
                self._t("load_complete") if ok else self._t("load_failed")
            )
            self._update_navigation_buttons()

    def _tab_index(self, page: QWebEnginePage) -> int:
        for index in range(self.tabs.count()):
            if self.tabs.widget(index).page() is page:
                return index
        return -1

    def current_page(self) -> QWebEnginePage | None:
        view = self.tabs.currentWidget()
        return view.page() if view else None

    def _sync_navigation(self, _index: int = -1):
        page = self.current_page()
        self._update_navigation_buttons()
        if page:
            title = page.title() or self._t("new_tab")
            self.setWindowTitle(f"{title} - Little Browser")
            self.address_bar.setText(
                page.url().toString() if page.url().scheme() != "about" else ""
            )
            self.statusBar().showMessage(self._t("browsing"))

    def _update_navigation_buttons(self):
        page = self.current_page()
        self.back_action.setEnabled(bool(page and page.history().canGoBack()))
        self.forward_action.setEnabled(bool(page and page.history().canGoForward()))

    def navigate(self):
        url = normalize_address(self.address_bar.text())
        page = self.current_page()
        if url and page:
            page.setUrl(url)
            self.address_bar.clearFocus()

    def focus_address(self):
        self.address_bar.setFocus(Qt.FocusReason.ShortcutFocusReason)
        self.address_bar.selectAll()

    def go_back(self):
        page = self.current_page()
        if page and page.history().canGoBack():
            page.back()

    def go_forward(self):
        page = self.current_page()
        if page and page.history().canGoForward():
            page.forward()

    def reload_page(self):
        page = self.current_page()
        if page:
            page.triggerAction(QWebEnginePage.WebAction.Reload)

    def go_home(self):
        page = self.current_page()
        if page:
            page.setHtml(home_html(self.language))
            self.address_bar.clear()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Little Browser")
    window = BrowserWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
