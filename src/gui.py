import sys
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Qt, Signal
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from extract_text import extract_text
from generate_report import format_report, generate_client_report


class ReportWorker(QObject):
    finished = Signal(str)
    failed = Signal(str)

    def __init__(self, file_path: str, client_name: str):
        super().__init__()
        self.file_path = file_path
        self.client_name = client_name

    def run(self):
        try:
            document_text = extract_text(self.file_path)

            report_data = generate_client_report(
                document_text,
                self.client_name,
            )

            report = format_report(report_data)

            self.finished.emit(report)

        except Exception as error:
            self.failed.emit(str(error))


class DropLabel(QLabel):
    def __init__(self):
        super().__init__()

        self.setText("Glissez-déposez un document ici")
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("""
            QLabel {
                border: 2px dashed gray;
                padding: 30px;
                font-size: 16px;
            }
        """)

        self.setAcceptDrops(True)
        self.file_path = None

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        urls = event.mimeData().urls()

        if urls:
            path = urls[0].toLocalFile()
            self.file_path = path
            self.setText(f"Document sélectionné :\n{Path(path).name}")


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Analyse documentaire IA")
        self.resize(800, 600)

        self.thread = None
        self.worker = None
        self.current_report = ""

        self.client_input = QLineEdit()
        self.client_input.setPlaceholderText("Nom du client")

        self.drop_zone = DropLabel()

        self.generate_button = QPushButton("Générer le rapport")

        self.save_button = QPushButton("Sauvegarder le rapport")
        self.save_button.setEnabled(False)

        self.report_box = QTextEdit()
        self.report_box.setReadOnly(True)

        layout = QVBoxLayout()
        layout.addWidget(self.client_input)
        layout.addWidget(self.drop_zone)
        layout.addWidget(self.generate_button)
        layout.addWidget(self.save_button)
        layout.addWidget(self.report_box)

        self.setLayout(layout)

        self.generate_button.clicked.connect(self.generate_report)
        self.save_button.clicked.connect(self.save_report_as)

    def generate_report(self):
        client_name = self.client_input.text().strip()
        file_path = self.drop_zone.file_path

        if not client_name:
            QMessageBox.warning(
                self,
                "Erreur",
                "Veuillez entrer un nom de client.",
            )
            return

        if not file_path:
            QMessageBox.warning(
                self,
                "Erreur",
                "Veuillez sélectionner un document.",
            )
            return

        self.generate_button.setEnabled(False)
        self.save_button.setEnabled(False)
        self.generate_button.setText("Génération en cours...")
        self.report_box.setPlainText(
            "Analyse du document en cours, veuillez patienter..."
        )

        self.thread = QThread()
        self.worker = ReportWorker(file_path, client_name)

        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)

        self.worker.finished.connect(self.on_report_finished)
        self.worker.failed.connect(self.on_report_failed)

        self.worker.finished.connect(self.thread.quit)
        self.worker.failed.connect(self.thread.quit)

        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.failed.connect(self.worker.deleteLater)

        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def on_report_finished(self, report: str):
        self.current_report = report

        self.report_box.setPlainText(report)

        reports_dir = Path("reports")
        reports_dir.mkdir(exist_ok=True)

        client_name = self.client_input.text().strip()
        safe_client_name = client_name.lower().replace(" ", "_")

        output_path = reports_dir / f"rapport_{safe_client_name}.txt"
        output_path.write_text(report, encoding="utf-8")

        self.generate_button.setEnabled(True)
        self.generate_button.setText("Générer le rapport")
        self.save_button.setEnabled(True)

        QMessageBox.information(
            self,
            "Succès",
            f"Rapport généré et sauvegardé :\n{output_path}",
        )

    def on_report_failed(self, error_message: str):
        QMessageBox.critical(self, "Erreur", error_message)

        self.generate_button.setEnabled(True)
        self.generate_button.setText("Générer le rapport")

        if self.current_report:
            self.save_button.setEnabled(True)

    def save_report_as(self):
        if not self.current_report:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Sauvegarder le rapport",
            "rapport.txt",
            "Fichiers texte (*.txt)",
        )

        if not file_path:
            return

        Path(file_path).write_text(
            self.current_report,
            encoding="utf-8",
        )

        QMessageBox.information(
            self,
            "Succès",
            "Rapport sauvegardé avec succès.",
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())