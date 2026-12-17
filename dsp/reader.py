import os
from dsp.signal import Signal
import re
from docx import Document

class Reader(Signal):

    def __init__(self, indices, values, name="Signal"):
        super().__init__(indices, values, name)

    @staticmethod
    def read_signal(file_path):
        indices = []
        values = []

        try:
            with open(file_path, "r", encoding="utf-8-sig") as file:
                lines = file.readlines()
        except UnicodeDecodeError:
            with open(file_path, "r", encoding="latin-1") as file:
                lines = file.readlines()

        for line in lines:
            parts = line.split()
            # Skip blank lines or single-number header lines
            if len(parts) < 2:
                continue

            try:
                indices.append(float(parts[0]))
                values.append(float(parts[1]))
            except ValueError:
                continue

        # Fallback for plain value-per-line files (e.g. Lab 7 class/test signals).
        if not values:
            indices = []
            for line in lines:
                line = line.strip()
                if not line:
                    continue

                parts = line.split()
                try:
                    if len(parts) == 1:
                        values.append(float(parts[0]))
                        indices.append(len(indices))
                    else:
                        # Try index/value pair first, then fallback to last numeric token.
                        try:
                            indices.append(float(parts[0]))
                            values.append(float(parts[1]))
                        except ValueError:
                            values.append(float(parts[-1]))
                            indices.append(len(indices))
                except ValueError:
                    continue

        name = os.path.basename(file_path)
        return Reader(indices, values, name=name)

    @staticmethod
    def read_amplitude_phases_docx(file_path):
        document = Document(file_path)
        content = []
        for paragraph in document.paragraphs:
            content.append(paragraph.text)

        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    content.append(cell.text)

        text = "\n".join(content)
        numbers = re.findall(
            r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?",text)
        numbers = [float(number) for number in numbers]
        if len(numbers)<3:
            raise ValueError("Invalid DOCX file format.")

        signal_type = numbers[0]
        periodic = numbers[1]
        numer_of_samples = int(numbers[2])
        data = numbers[3:]
        if len(data)!=numer_of_samples*2:
            raise ValueError(
                "Invalid number of Amplitude and Phase values."
            )
        amplitudes = data[0::2]
        phases = data[1::2]
        return amplitudes,phases