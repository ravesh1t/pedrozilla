"""Barra lateral vertical de pestañas, al estilo Zen Browser.

El ``QTabWidget`` sigue siendo la fuente de verdad (grupos, vista dividida,
sesión y pruebas dependen de él); esta barra solo refleja su estado y reenvía
las acciones del usuario. Se puede colapsar a una franja de iconos.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QPoint, QRect, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QStyle,
    QStyledItemDelegate,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .icons import icon
from .tokens import active_theme, theme_tokens

#: Métricas de fila compartidas con el resto del chrome.
ROW_HEIGHT = 38
ROW_MARGIN = 4
ROW_RADIUS = 10
FAVICON_SIZE = 18
CLOSE_SIZE = 14
EXPANDED_WIDTH = 232
COLLAPSED_WIDTH = 58


def _tokens():
    return theme_tokens(active_theme())


class _SidebarDelegate(QStyledItemDelegate):
    """Pinta cada pestaña: favicon, título truncado y botón de cerrar."""

    def __init__(self, sidebar: TabSidebar) -> None:
        super().__init__(sidebar)
        self._sidebar = sidebar

    def sizeHint(self, option, index) -> QSize:  # noqa: N802 (API de Qt)
        return QSize(0, ROW_HEIGHT)

    def paint(self, painter: QPainter, option, index) -> None:  # noqa: N802
        tokens = _tokens()
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
        row = option.rect.adjusted(ROW_MARGIN, 2, -ROW_MARGIN, -2)

        if selected:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(tokens.selected))
            painter.drawRoundedRect(row, ROW_RADIUS, ROW_RADIUS)
            painter.setBrush(QColor(tokens.accent))
            painter.drawRoundedRect(QRect(row.left(), row.top() + 6, 3, row.height() - 12), 2, 2)
        elif hovered:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(tokens.hover))
            painter.drawRoundedRect(row, ROW_RADIUS, ROW_RADIUS)

        colour = QColor(tokens.selected_text if selected else tokens.text)
        if self._sidebar.is_collapsed:
            icon_rect = QRect(
                row.center().x() - FAVICON_SIZE // 2,
                row.center().y() - FAVICON_SIZE // 2,
                FAVICON_SIZE,
                FAVICON_SIZE,
            )
        else:
            icon_rect = QRect(
                row.left() + 9,
                row.center().y() - FAVICON_SIZE // 2,
                FAVICON_SIZE,
                FAVICON_SIZE,
            )
        item_icon = index.data(Qt.ItemDataRole.DecorationRole)
        if item_icon is not None and not item_icon.isNull():
            item_icon.paint(painter, icon_rect)
        else:
            icon("window", tokens.text_muted, FAVICON_SIZE).paint(painter, icon_rect)

        if self._sidebar.is_collapsed:
            painter.restore()
            return

        text_left = icon_rect.right() + 10
        text_right = row.right() - (CLOSE_SIZE + 16)
        text = index.data(Qt.ItemDataRole.DisplayRole) or ""
        font = QFont(option.font)
        font.setPointSizeF(max(8.0, font.pointSizeF()))
        painter.setFont(font)
        painter.setPen(colour)
        elided = painter.fontMetrics().elidedText(
            text, Qt.TextElideMode.ElideRight, max(0, text_right - text_left)
        )
        painter.drawText(
            QRect(text_left, row.top(), max(0, text_right - text_left), row.height()),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            elided,
        )

        if selected or hovered:
            close_rect = self.close_rect(option.rect)
            icon("x", tokens.text_muted, CLOSE_SIZE).paint(painter, close_rect)

        painter.restore()

    @staticmethod
    def close_rect(row: QRect) -> QRect:
        return QRect(
            row.right() - CLOSE_SIZE - 10,
            row.center().y() - CLOSE_SIZE // 2,
            CLOSE_SIZE,
            CLOSE_SIZE,
        )


class TabSidebar(QFrame):
    """Lista vertical de pestañas sincronizada con la ventana."""

    activated = Signal(int)
    closeRequested = Signal(int)
    newTabRequested = Signal()
    contextRequested = Signal(int, QPoint)
    moved = Signal(int, int)
    collapsedChanged = Signal(bool)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("TabSidebar")
        self._collapsed = False
        self._syncing = False
        self._hovered_row = -1

        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        header = QHBoxLayout()
        header.setContentsMargins(2, 0, 2, 0)
        header.setSpacing(4)

        self.new_button = QToolButton()
        self.new_button.setObjectName("SidebarButton")
        self.new_button.setToolTip("Nueva pestaña (Ctrl+T)")
        self.new_button.setAutoRaise(True)
        self.new_button.setFixedSize(28, 28)
        self.new_button.setIcon(icon("plus", _tokens().text, 18))
        self.new_button.clicked.connect(self.newTabRequested)
        header.addWidget(self.new_button)
        header.addStretch(1)

        self.collapse_button = QToolButton()
        self.collapse_button.setObjectName("SidebarButton")
        self.collapse_button.setToolTip("Colapsar barra de pestañas")
        self.collapse_button.setAutoRaise(True)
        self.collapse_button.setFixedSize(28, 28)
        self.collapse_button.setIcon(icon("panel-left", _tokens().text, 18))
        self.collapse_button.clicked.connect(self.toggle_collapsed)
        header.addWidget(self.collapse_button)
        layout.addLayout(header)

        self.list = QListWidget()
        self.list.setObjectName("SidebarList")
        self.list.setFrameShape(QFrame.Shape.NoFrame)
        self.list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.list.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.list.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.list.setMouseTracking(True)
        self.list.setUniformItemSizes(True)
        self.list.setWordWrap(False)
        self.list.setItemDelegate(_SidebarDelegate(self))
        self.list.itemClicked.connect(lambda item: self.activated.emit(self.list.row(item)))
        self.list.customContextMenuRequested.connect(self._context_menu)
        self.list.model().rowsMoved.connect(self._rows_moved)
        self.list.viewport().installEventFilter(self)
        layout.addWidget(self.list, 1)

        self.refresh_icons()
        self.set_collapsed(False, emit=False)

    # -- estado -------------------------------------------------------------
    @property
    def is_collapsed(self) -> bool:
        return self._collapsed

    def set_collapsed(self, collapsed: bool, *, emit: bool = True) -> None:
        self._collapsed = collapsed
        self.setFixedWidth(COLLAPSED_WIDTH if collapsed else EXPANDED_WIDTH)
        self.collapse_button.setToolTip(
            "Expandir barra de pestañas" if collapsed else "Colapsar barra de pestañas"
        )
        self.list.setViewMode(QListWidget.ViewMode.ListMode)
        self.list.setSpacing(0)
        if collapsed:
            # En modo iconos no hay texto: el tooltip sigue disponible.
            self.list.setStyleSheet("QListWidget#SidebarList::item { padding: 0; }")
        else:
            self.list.setStyleSheet("")
        self.list.viewport().update()
        if emit:
            self.collapsedChanged.emit(collapsed)

    def toggle_collapsed(self) -> None:
        self.set_collapsed(not self._collapsed)

    def refresh_icons(self) -> None:
        tokens = _tokens()
        self.new_button.setIcon(icon("plus", tokens.text, 18))
        self.collapse_button.setIcon(icon("panel-left", tokens.text, 18))

    # -- sincronización -----------------------------------------------------
    def sync(self, tabs) -> None:
        """Reconstruye la lista desde el ``QTabWidget`` de la ventana."""
        if self._syncing:
            return
        self._syncing = True
        try:
            current = tabs.currentIndex()
            bar = tabs.tabBar()
            self.list.clear()
            for index in range(tabs.count()):
                item = QListWidgetItem(tabs.tabText(index))
                item.setIcon(tabs.tabIcon(index))
                tooltip = tabs.tabToolTip(index) or tabs.tabText(index)
                item.setToolTip(tooltip)
                item.setData(Qt.ItemDataRole.UserRole, index)
                if not bar.isTabVisible(index):
                    item.setHidden(True)
                self.list.addItem(item)
            if 0 <= current < self.list.count():
                self.list.setCurrentRow(current)
            self.list.setVisible(any(not self.list.item(i).isHidden() for i in range(self.list.count())))
        finally:
            self._syncing = False

    def _rows_moved(self, parent, start, end, destination, row) -> None:
        if self._syncing:
            return
        if start == end and start <= row <= start + 1:
            return
        target = row if row < start else row - 1
        self.moved.emit(start, target)

    def _context_menu(self, position) -> None:
        item = self.list.itemAt(position)
        if item is not None:
            self.contextRequested.emit(
                self.list.row(item), self.list.viewport().mapToGlobal(position)
            )

    # -- interacción --------------------------------------------------------
    def eventFilter(self, obj, event):  # noqa: N802 (API de Qt)
        if obj is self.list.viewport():
            if event.type() == QEvent.Type.MouseMove:
                row = self.list.indexAt(event.position().toPoint()).row()
                if row != self._hovered_row:
                    self._hovered_row = row
                    self.list.viewport().update()
            elif event.type() == QEvent.Type.Leave:
                self._hovered_row = -1
                self.list.viewport().update()
            elif event.type() == QEvent.Type.MouseButtonRelease:
                item = self.list.itemAt(event.position().toPoint())
                if item is not None:
                    rect = self.list.visualItemRect(item)
                    if not self._collapsed and _SidebarDelegate.close_rect(rect).contains(
                        event.position().toPoint()
                    ):
                        self.closeRequested.emit(self.list.row(item))
                        return True
            elif event.type() == QEvent.Type.MouseButtonPress:
                if event.button() == Qt.MouseButton.MiddleButton:
                    item = self.list.itemAt(event.position().toPoint())
                    if item is not None:
                        self.closeRequested.emit(self.list.row(item))
                        return True
        return super().eventFilter(obj, event)
