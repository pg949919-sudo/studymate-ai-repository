import sys
import requests
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QLineEdit, QComboBox, QMessageBox,
    QDialog, QFormLayout
)

APP_NAME = "StudyMate AI"
DEFAULT_MODEL = "openai/gpt-4o-mini"
API_URL = "https://openrouter.ai/api/v1/chat/completions"

class SettingsDialog(QDialog):
    def __init__(self, settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.setWindowTitle("StudyMate AI Settings")
        self.setMinimumWidth(440)
        layout = QFormLayout(self)
        self.key = QLineEdit(settings.value("api_key", ""))
        self.key.setEchoMode(QLineEdit.Password)
        self.key.setPlaceholderText("sk-or-...")
        self.model = QLineEdit(settings.value("model", DEFAULT_MODEL))
        layout.addRow("OpenRouter API key", self.key)
        layout.addRow("Model", self.model)
        save = QPushButton("Save settings")
        save.clicked.connect(self.save)
        layout.addRow(save)

    def save(self):
        self.settings.setValue("api_key", self.key.text().strip())
        self.settings.setValue("model", self.model.text().strip() or DEFAULT_MODEL)
        self.accept()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("StudyMateAI", "StudyMateAI")
        self.setWindowTitle("StudyMate AI")
        self.resize(1000, 720)
        self.setMinimumSize(760, 560)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(14)

        header = QHBoxLayout()
        title = QLabel("StudyMate AI")
        title.setObjectName("title")
        subtitle = QLabel("Your personal AI study companion")
        subtitle.setObjectName("subtitle")
        title_box = QVBoxLayout()
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch()
        settings_btn = QPushButton("⚙ Settings")
        settings_btn.clicked.connect(self.open_settings)
        header.addWidget(settings_btn)
        root.addLayout(header)

        mode_row = QHBoxLayout()
        self.mode = QComboBox()
        self.mode.addItem("Explain a topic", "explain")
        self.mode.addItem("Summarize notes", "summarize")
        self.mode.addItem("Generate a quiz", "quiz")
        self.mode.addItem("Study chat", "chat")
        self.level = QComboBox()
        self.level.addItems(["School", "College", "University", "Beginner"])
        mode_row.addWidget(QLabel("Mode"))
        mode_row.addWidget(self.mode, 2)
        mode_row.addWidget(QLabel("Level"))
        mode_row.addWidget(self.level, 1)
        root.addLayout(mode_row)

        root.addWidget(QLabel("Your topic, question, or notes"))
        self.prompt = QTextEdit()
        self.prompt.setPlaceholderText("Type a topic or paste your study notes here...")
        root.addWidget(self.prompt, 2)

        actions = QHBoxLayout()
        self.status = QLabel("Ready")
        self.status.setObjectName("status")
        actions.addWidget(self.status)
        actions.addStretch()
        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self.prompt.clear)
        self.ask_btn = QPushButton("Generate answer")
        self.ask_btn.setObjectName("primary")
        self.ask_btn.clicked.connect(self.ask)
        actions.addWidget(clear_btn)
        actions.addWidget(self.ask_btn)
        root.addLayout(actions)

        root.addWidget(QLabel("StudyMate's response"))
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setPlaceholderText("Your answer will appear here...")
        root.addWidget(self.output, 3)

        self.setStyleSheet("""
            QWidget { background: #10131b; color: #edf1fa; font-family: Segoe UI; font-size: 14px; }
            QLabel#title { font-size: 30px; font-weight: 700; color: #ffffff; }
            QLabel#subtitle, QLabel#status { color: #9ba8bd; }
            QTextEdit, QLineEdit, QComboBox {
                background: #1a2030; border: 1px solid #303a50; border-radius: 10px;
                padding: 11px; selection-background-color: #526dff;
            }
            QPushButton {
                background: #252e42; border: 1px solid #3b4965; border-radius: 9px;
                padding: 10px 16px; font-weight: 600;
            }
            QPushButton:hover { background: #303d58; }
            QPushButton#primary { background: #526dff; border: none; color: white; }
            QPushButton#primary:hover { background: #6b82ff; }
        """)

    def open_settings(self):
        dialog = SettingsDialog(self.settings, self)
        dialog.exec()

    def ask(self):
        prompt = self.prompt.toPlainText().strip()
        if not prompt:
            QMessageBox.information(self, "Add your question", "Type a topic, question, or notes first.")
            return
        api_key = self.settings.value("api_key", "").strip()
        if not api_key:
            QMessageBox.information(
                self, "OpenRouter key needed",
                "Add your own OpenRouter API key in Settings. StudyMate saves it on this device."
            )
            self.open_settings()
            api_key = self.settings.value("api_key", "").strip()
            if not api_key:
                return

        mode = self.mode.currentData()
        level = self.level.currentText()
        instructions = {
            "explain": "Explain the topic step by step, define key terms, and include a simple example.",
            "summarize": "Summarize these notes using clear headings and bullet points. Do not invent facts.",
            "quiz": "Create a practice quiz with a mix of question types. Put the answer key at the end.",
            "chat": "Answer the student's study question clearly and helpfully."
        }
        messages = [
            {"role": "system", "content": f"You are StudyMate AI, a friendly study assistant. Adapt to {level} level. {instructions[mode]} Use clear headings and simple language."},
            {"role": "user", "content": prompt}
        ]
        model = self.settings.value("model", DEFAULT_MODEL).strip() or DEFAULT_MODEL
        self.ask_btn.setEnabled(False)
        self.status.setText("Thinking...")
        QApplication.processEvents()
        try:
            response = requests.post(
                API_URL,
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json",
                         "HTTP-Referer": "https://github.com/", "X-Title": "StudyMate AI"},
                json={"model": model, "messages": messages, "temperature": 0.5},
                timeout=90
            )
            if response.status_code >= 400:
                try:
                    detail = response.json().get("error", {}).get("message", response.text[:500])
                except Exception:
                    detail = response.text[:500]
                raise RuntimeError(f"OpenRouter error ({response.status_code}): {detail}")
            data = response.json()
            answer = data["choices"][0]["message"]["content"]
            self.output.setPlainText(answer)
            self.status.setText("Done")
        except Exception as exc:
            self.status.setText("Request failed")
            QMessageBox.critical(self, "Could not generate answer", str(exc))
        finally:
            self.ask_btn.setEnabled(True)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
