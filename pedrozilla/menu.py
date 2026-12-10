"""Menú principal compacto y desplazable de Pedrozilla.

El menú nativo de Qt crece sin límite con las acciones, así que aquí se
presentan las entradas en un `QTreeWidget` dentro de un `QMenu`. La lista tiene
una altura máxima y scroll: todas las opciones siguen accesibles sin que el
desplegable ocupe media pantalla.

Cada fila se pinta con un delegado propio para que el resaltado sea un único
bloque continuo (icono + texto + atajo), los separadores ocupen todo el ancho
útil y los iconos se recoloreen con el color del texto de la fila.
"""
from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QEvent, QPoint, QRect, QSize, Qt, QTimer
from PySide6.QtGui import QAction, QColor, QFont, QFontMetrics, QKeyEvent, QPainter
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QHBoxLayout,
    QHeaderView,
    QMenu,
    QStyle,
    QStyledItemDelegate,
    QTreeWidget,
    QTreeWidgetItem,
    QWidget,
    QWidgetAction,
)

from .icons import menu_icon
from .tokens import active_theme, theme_tokens

#: Papel donde se guarda el tipo y la acción/submenú de cada fila.
ENTRY_ROLE = Qt.ItemDataRole.UserRole
ACTION_ROLE = Qt.ItemDataRole.UserRole + 1
SUBMENU_ROLE = Qt.ItemDataRole.UserRole + 2
SHORTCUT_ROLE = Qt.ItemDataRole.UserRole + 3

#: Métricas compartidas por todas las filas. Cambiarlas aquí mantiene el menú
#: coherente: misma altura, mismo padding y mismos puntos de alineación.
MENU_MIN_WIDTH = 390
ROW_HEIGHT = 36
SECTION_HEIGHT = 30
SEPARATOR_HEIGHT = 13
ROW_MARGIN = 6
ROW_PADDING = 10
ICON_SIZE = 16
ICON_GAP = 10
ROW_RADIUS = 6


def _tokens():
    """Tokens del tema activo, para colorear el menú como el resto del chrome."""
    return theme_tokens(active_theme())


@dataclass
class MenuEntry:
    """Una fila del menú principal."""

    kind: str  # section | action | separator | submenu
    text: str = ""
    action: QAction | None = None
    submenu: QMenu | None = None


def _with_alpha(color: QColor, alpha: int) -> QColor:
    """Copia ``color`` con transparencia, sin mutar el color original."""
    result = QColor(color)
    result.setAlpha(alpha)
    return result


class _MenuDelegate(QStyledItemDelegate):
    """Pinta secciones, separadores y filas completas del menú."""

    def __init__(self, tree: QTreeWidget) -> None:
        super().__init__(tree)
        self._tree = tree
        self._hovered_row: int = -1

    def set_hovered(self, item: QTreeWidgetItem | None) -> None:
        row = self._tree.indexOfTopLevelItem(item) if item is not None else -1
        if row != self._hovered_row:
            self._hovered_row = row
            self._tree.viewport().update()

    def sizeHint(self, option, index) -> QSize:  # noqa: N802 (API de Qt)
        kind = index.data(ENTRY_ROLE)
        if kind == "separator":
            return QSize(0, SEPARATOR_HEIGHT)
        if kind == "section":
            return QSize(0, SECTION_HEIGHT)
        return QSize(0, ROW_HEIGHT)

    def paint(self, painter: QPainter, option, index) -> None:  # noqa: N802
        kind = index.data(ENTRY_ROLE)
        if kind is None:
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # Se usa el ancho del viewport, no el de la celda, para que el fondo
        # cubra toda la fila de una sola pieza aunque haya columnas internas.
        row = QRect(0, option.rect.y(), self._tree.viewport().width(), option.rect.height())
        tokens = _tokens()
        text_color = QColor(tokens.text)
        muted = QColor(tokens.text_muted)

        if kind == "separator":
            line_color = QColor(tokens.border)
            left = row.left() + ROW_MARGIN + ROW_PADDING
            right = row.right() - ROW_MARGIN - ROW_PADDING
            middle = row.center().y()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            painter.fillRect(QRect(left, middle, right - left + 1, 1), line_color)
            painter.restore()
            return

        if kind == "section":
            font = QFont(option.font)
            font.setBold(True)
            font.setPointSizeF(max(7.5, font.pointSizeF() - 1.5))
            painter.setFont(font)
            painter.setPen(QColor(tokens.text_muted))
            text_rect = row.adjusted(ROW_MARGIN + ROW_PADDING, 0, -(ROW_MARGIN + ROW_PADDING), 0)
            painter.drawText(
                text_rect,
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                index.data(Qt.ItemDataRole.DisplayRole) or "",
            )
            painter.restore()
            return

        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hovered = index.row() == self._hovered_row
        action = index.data(ACTION_ROLE)
        disabled = action is not None and not action.isEnabled()

        if selected and not disabled:
            background = QColor(tokens.selected)
            foreground = QColor(tokens.selected_text)
        elif hovered and not disabled:
            background = QColor(tokens.hover)
            foreground = text_color
        else:
            background = None
            foreground = muted if disabled else text_color

        block = row.adjusted(ROW_MARGIN, 2, -ROW_MARGIN, -2)
        if background is not None:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(background)
            painter.drawRoundedRect(block, ROW_RADIUS, ROW_RADIUS)

        label = index.data(Qt.ItemDataRole.DisplayRole) or ""
        shortcut = index.data(SHORTCUT_ROLE) or ""
        is_submenu = index.data(SUBMENU_ROLE) is not None

        content_left = row.left() + ROW_MARGIN + ROW_PADDING
        content_right = row.right() - ROW_MARGIN - ROW_PADDING

        # Icono cuadrado de 16 px: todos los textos empiezan en la misma x y
        # se recolorea con el color actual de la fila.
        icon_rect = QRect(
            content_left,
            row.center().y() - ICON_SIZE // 2,
            ICON_SIZE,
            ICON_SIZE,
        )
        menu_icon(label, foreground.name()).paint(painter, icon_rect)

        text_left = icon_rect.right() + 1 + ICON_GAP
        right_reserved = 20 if is_submenu else 0
        if shortcut:
            shortcut_font = QFont(option.font)
            shortcut_font.setPointSizeF(max(7.5, shortcut_font.pointSizeF() - 1.0))
            shortcut_width = QFontMetrics(shortcut_font).horizontalAdvance(shortcut)
            right_reserved = max(right_reserved, shortcut_width + 14)

        text_width = max(0, content_right - right_reserved - text_left)
        font = QFont(option.font)
        painter.setFont(font)
        painter.setPen(foreground)
        metrics = painter.fontMetrics()
        elided = metrics.elidedText(label, Qt.TextElideMode.ElideRight, text_width)
        text_rect = QRect(text_left, row.top(), text_width, row.height())
        painter.drawText(
            text_rect,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            elided,
        )

        if shortcut:
            painter.setFont(shortcut_font)
            painter.setPen(_with_alpha(foreground, 150))
            shortcut_rect = row.adjusted(text_left, 0, -(ROW_MARGIN + ROW_PADDING), 0)
            painter.drawText(
                shortcut_rect,
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                shortcut,
            )

        if is_submenu:
            painter.setFont(font)
            painter.setPen(_with_alpha(foreground, 170))
            arrow_rect = row.adjusted(text_left, 0, -(ROW_MARGIN + ROW_PADDING), 0)
            painter.drawText(
                arrow_rect,
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                "▸",
            )

        painter.restore()


class _MenuTree(QTreeWidget):
    """Árbol que declara la altura real de su contenido, acotada al máximo."""

    def sizeHint(self) -> QSize:  # noqa: N802 (API de Qt)
        base = super().sizeHint()
        height = 2 * self.frameWidth()
        for index in range(self.topLevelItemCount()):
            item = self.topLevelItem(index)
            if item is not None:
                height += item.sizeHint(0).height()
        height = max(1, min(height, self.maximumHeight()))
        return QSize(max(base.width(), MENU_MIN_WIDTH), height)


class ScrollableMenu(QMenu):
    """QMenu con las entradas en una lista desplazable."""

    def __init__(self, entries: list[MenuEntry], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("PedrozillaMainMenu")
        self.entries = list(entries)
        self._tree = self._build_tree()
        self._tree.installEventFilter(self)
        self._tree.viewport().installEventFilter(self)
        self._tree.itemClicked.connect(self._activate)
        self._tree.itemEntered.connect(self._on_item_entered)
        self.aboutToShow.connect(self._focus_tree)

        holder = QWidget(self)
        layout = QHBoxLayout(holder)
        layout.setContentsMargins(ROW_MARGIN, ROW_MARGIN, ROW_MARGIN, ROW_MARGIN)
        layout.addWidget(self._tree)

        container = QWidgetAction(self)
        container.setDefaultWidget(holder)
        self.addAction(container)

    @property
    def tree(self) -> QTreeWidget:
        """Lista interna (útil para pruebas y depuración)."""
        return self._tree

    def sizeHint(self) -> QSize:  # noqa: N802 (API de Qt)
        """Calcula el tamaño desde la lista, sin caché del QMenu interno."""
        base = super().sizeHint()
        tree = getattr(self, "_tree", None)
        if tree is None:
            return base
        hint = tree.sizeHint()
        return QSize(
            max(base.width(), hint.width() + 2 * ROW_MARGIN),
            hint.height() + 2 * ROW_MARGIN,
        )

    # -- construcción -------------------------------------------------------
    def _build_tree(self) -> QTreeWidget:
        tree = _MenuTree()
        tree.setObjectName("PedrozillaMenuList")
        tree.setColumnCount(1)
        tree.setHeaderHidden(True)
        tree.setIndentation(0)
        tree.setRootIsDecorated(False)
        tree.setItemsExpandable(False)
        tree.setExpandsOnDoubleClick(False)
        tree.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        tree.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tree.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        tree.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # Scroll oculto visualmente, pero funcional con rueda/teclado/trackpad.
        tree.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        tree.setMouseTracking(True)
        tree.header().setStretchLastSection(True)
        tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        tree.setColumnWidth(0, MENU_MIN_WIDTH)
        tree.setMinimumWidth(MENU_MIN_WIDTH)

        base_font = tree.font()
        base_font.setPointSizeF(10.0)
        tree.setFont(base_font)

        screen = QApplication.primaryScreen()
        available = screen.availableGeometry().height() if screen else 900
        # Menú largo hacia abajo: aprovecha casi toda la pantalla, pero deja
        # margen para no tocar los bordes del escritorio.
        tree.setMaximumHeight(max(360, min(available - 80, int(available * 0.88))))
        self._apply_palette(tree)

        self._delegate = _MenuDelegate(tree)
        tree.setItemDelegate(self._delegate)

        for entry in self.entries:
            if entry.kind == "separator":
                self._add_separator(tree)
                continue
            self._add_row(tree, entry)
        return tree

    @staticmethod
    def _apply_palette(tree: QTreeWidget) -> None:
        tokens = _tokens()
        window = tokens.surface_elevated
        text = tokens.text
        tree.setStyleSheet(
            f"""
            QTreeWidget#PedrozillaMenuList {{
                background: {window}; color: {text}; border: 0; outline: 0;
            }}
            QTreeWidget#PedrozillaMenuList::item {{
                background: transparent; border: 0; padding: 0; margin: 0;
            }}
            QScrollBar:vertical {{ background: transparent; width: 0px; margin: 0px; }}
            QScrollBar::handle:vertical {{ background: transparent; min-height: 0px; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                height: 0; background: transparent;
            }}
            """
        )

    @staticmethod
    def _add_separator(tree: QTreeWidget) -> None:
        item = QTreeWidgetItem(tree)
        item.setFlags(Qt.ItemFlag.ItemIsEnabled)
        item.setSizeHint(0, QSize(10, SEPARATOR_HEIGHT))
        item.setData(0, ENTRY_ROLE, "separator")

    @staticmethod
    def _add_row(tree: QTreeWidget, entry: MenuEntry) -> None:
        item = QTreeWidgetItem(tree)
        if entry.kind == "section":
            item.setText(0, entry.text)
            item.setFlags(Qt.ItemFlag.ItemIsEnabled)
            font = item.font(0)
            font.setBold(True)
            item.setFont(0, font)
            item.setSizeHint(0, QSize(10, SECTION_HEIGHT))
            item.setData(0, ENTRY_ROLE, "section")
            return

        item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
        item.setSizeHint(0, QSize(10, ROW_HEIGHT))
        item.setText(0, entry.text)
        if entry.action is not None:
            shortcut = entry.action.shortcut().toString()
            if shortcut:
                item.setData(0, SHORTCUT_ROLE, shortcut)
            if not entry.action.isEnabled():
                item.setFlags(Qt.ItemFlag.ItemIsEnabled)
            item.setData(0, ENTRY_ROLE, "action")
            item.setData(0, ACTION_ROLE, entry.action)
        elif entry.submenu is not None:
            item.setData(0, ENTRY_ROLE, "submenu")
            item.setData(0, SUBMENU_ROLE, entry.submenu)

    # -- interacción --------------------------------------------------------
    def _on_item_entered(self, item: QTreeWidgetItem | None, _column: int = 0) -> None:
        self._delegate.set_hovered(item)

    def _focus_tree(self) -> None:
        first = None
        for index in range(self._tree.topLevelItemCount()):
            item = self._tree.topLevelItem(index)
            if item.data(0, ENTRY_ROLE) == "action":
                first = item
                break
        if first is not None:
            self._tree.setCurrentItem(first)
        QTimer.singleShot(0, self._tree.setFocus)

    def _move_current(self, step: int) -> None:
        """Mueve la selección saltando títulos y separadores."""
        count = self._tree.topLevelItemCount()
        current = self._tree.currentItem()
        row = self._tree.indexOfTopLevelItem(current) if current is not None else -1
        index = row + step
        while 0 <= index < count:
            item = self._tree.topLevelItem(index)
            if item.data(0, ENTRY_ROLE) in ("action", "submenu"):
                self._tree.setCurrentItem(item)
                self._tree.scrollToItem(item)
                return
            index += step

    def _activate(self, item: QTreeWidgetItem | None, _column: int = 0) -> None:
        if item is None:
            return
        kind = item.data(0, ENTRY_ROLE)
        if kind == "action":
            action = item.data(0, ACTION_ROLE)
            if action is not None and action.isEnabled():
                action.trigger()
                self.close()
        elif kind == "submenu":
            submenu = item.data(0, SUBMENU_ROLE)
            if submenu is not None:
                rect = self._tree.visualItemRect(item)
                point = QPoint(self._tree.viewport().width() - 4, rect.top())
                submenu.exec(self._tree.viewport().mapToGlobal(point))

    def eventFilter(self, obj, event):  # noqa: N802 (API de Qt)
        if obj is self._tree.viewport():
            if event.type() == QEvent.Type.Leave:
                self._delegate.set_hovered(None)
            elif event.type() == QEvent.Type.MouseMove:
                self._delegate.set_hovered(self._tree.itemAt(event.position().toPoint()))

        if (
            obj is self._tree
            and event.type() == QEvent.Type.KeyPress
            and isinstance(event, QKeyEvent)
        ):
            if event.key() == Qt.Key.Key_Down:
                self._move_current(1)
                return True
            if event.key() == Qt.Key.Key_Up:
                self._move_current(-1)
                return True
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self._activate(self._tree.currentItem())
                return True
            if event.key() == Qt.Key.Key_Escape:
                self.close()
                return True
            if event.key() == Qt.Key.Key_Right:
                item = self._tree.currentItem()
                if item is not None and item.data(0, ENTRY_ROLE) == "submenu":
                    self._activate(item)
                    return True
        return super().eventFilter(obj, event)
