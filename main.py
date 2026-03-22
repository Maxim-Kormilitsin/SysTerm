import sys
import datetime
import random
import os


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


try:
    import ctypes

    myappid = 'systerm.learning.dictionary.v1'
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except Exception:
    pass

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QListWidget, QListWidgetItem, QTextEdit,
    QFrame, QProgressBar
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon

try:
    from database import session, Card
    from ai_service import get_new_card
except ImportError:
    session = None


    def get_new_card(r, exclude_titles=None):
        return {"title": "Ошибка", "role": "Система", "content": "Файлы не найдены"}


class ITDictionaryApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Самообучалка SysTerm")

        icon_path = resource_path('SysTerm.ico')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.resize(1200, 800)
        self.setStyleSheet("background-color: #1A1C1E; color: white;")

        self.init_ui()
        self.load_history()

    def init_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        sidebar = QFrame()
        sidebar.setFixedWidth(380)
        sidebar.setStyleSheet("background-color: #121417; border-right: 1px solid #2D2F31;")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)

        header_label = QLabel("<b>База знаний</b>")
        header_label.setFont(QFont("Arial", 18))
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_label.setStyleSheet("margin-bottom: 15px; color: white;")
        sidebar_layout.addWidget(header_label)

        self.history_list = QListWidget()
        self.history_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.history_list.setWordWrap(True)
        self.history_list.setStyleSheet("""
            QListWidget {
                background-color: transparent;
                border: none;
                outline: none;
            }
            QListWidget::item {
                background-color: #2D2F31;
                margin-bottom: 8px;
                padding: 15px;
                border-radius: 8px;
                color: white;
            }
            QListWidget::item:selected {
                background-color: #3D3F41;
                border: 2px solid #3498db;
            }
        """)
        self.history_list.itemClicked.connect(self.on_item_clicked)
        sidebar_layout.addWidget(self.history_list)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setRange(0, 0)
        sidebar_layout.addWidget(self.progress_bar)

        self.btn_generate = QPushButton("Генерировать тему")
        self.btn_generate.setFixedHeight(50)
        self.btn_generate.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_generate.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border-radius: 10px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #2980b9; }
            QPushButton:disabled { background-color: #555; }
        """)
        self.btn_generate.clicked.connect(self.on_generate_click)
        sidebar_layout.addWidget(self.btn_generate)

        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(40, 40, 40, 40)

        self.label_role = QLabel("Специализация: не выбрана")
        self.label_role.setStyleSheet("color: #3498db; font-style: italic; font-size: 14px;")
        content_layout.addWidget(self.label_role)

        self.label_title = QLabel("Выберите карточку или сгенерируйте новую")
        self.label_title.setWordWrap(True)
        self.label_title.setStyleSheet("font-size: 28px; font-weight: bold; margin-top: 10px;")
        content_layout.addWidget(self.label_title)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #2D2F31; margin-top: 10px; margin-bottom: 10px;")
        content_layout.addWidget(line)

        self.text_content = QTextEdit()
        self.text_content.setReadOnly(True)
        self.text_content.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.text_content.setStyleSheet("border: none; font-size: 16px; line-height: 1.6; color: #E0E0E0;")
        content_layout.addWidget(self.text_content)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_widget)

        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

    def load_history(self):
        if not session: return
        self.history_list.clear()
        try:
            cards = session.query(Card).order_by(Card.date_added.desc()).all()
            for card in cards:
                item = QListWidgetItem(card.title if card.title else "Без темы")
                item.setData(Qt.ItemDataRole.UserRole, card)
                self.history_list.addItem(item)
        except Exception:
            pass

    def on_item_clicked(self, item):
        card = item.data(Qt.ItemDataRole.UserRole)
        self.show_details(card)

    def show_details(self, card):
        self.label_title.setText(card.title if card.title else "Без заголовка")
        self.label_role.setText(f"Специализация: {card.role}")
        self.text_content.setPlainText(card.content if card.content else "Нет описания")

    def on_generate_click(self):
        if not session: return
        try:
            existing_titles = [c.title for c in session.query(Card.title).all()]
        except Exception:
            existing_titles = []

        self.btn_generate.setEnabled(False)
        self.progress_bar.setVisible(True)
        QApplication.processEvents()

        roles = ["Python Developer", "System Administrator", "Network Engineer", "SRE Engineer"]
        data = get_new_card(random.choice(roles), exclude_titles=existing_titles)

        title = data.get('title') or data.get('Title')
        content = data.get('content') or data.get('Content')
        role = data.get('role') or data.get('Role', 'IT')

        if title and title != "Ошибка":
            try:
                new_card = Card(
                    role=role,
                    title=title,
                    content=content,
                    date_added=datetime.datetime.utcnow()
                )
                session.add(new_card)
                session.commit()
                self.load_history()
                self.show_details(new_card)
                self.history_list.setCurrentRow(0)
            except Exception:
                pass

        self.progress_bar.setVisible(False)
        self.btn_generate.setEnabled(True)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ITDictionaryApp()
    window.show()
    sys.exit(app.exec())