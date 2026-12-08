
from tkinter import Tk, filedialog

from docx import Document

from dsp.reader import Reader
from dsp.signal import Signal

from signalcompare import (
    SignalComapreAmplitude,
    SignalComaprePhaseShift
)


def read_amplitude_phase_docx(file_path):

    document = Document(file_path)

    content = []

    for paragraph in document.paragraphs:
        content.append(paragraph.text)

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                content.append(cell.text)

    import re

    text = "\n".join(content)

    numbers = re.findall(
        r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?",
        text
    )

    numbers = [float(number) for number in numbers]

    if len(numbers) < 3:
        raise ValueError("Invalid DOCX file.")

    number_of_samples = int(numbers[2])

    data = numbers[3:]

    if len(data) != number_of_samples * 2:
        raise ValueError("Invalid Amplitude and Phase data.")

    amplitudes = data[0::2]
    phases = data[1::2]

    return amplitudes, phases


def main():

    root = Tk()
    root.withdraw()

    # ==========================================
    # STEP 1: Read original TXT signal
    # ==========================================

    txt_path = filedialog.askopenfilename(
        title="Select Original Signal TXT",
        filetypes=[("Text Files", "*.txt")]
    )

    if not txt_path:
        return

    original_signal = Reader.read_signal(txt_path)

    # ==========================================
    # STEP 2: Enter Sampling Frequency
    # ==========================================

    from tkinter import simpledialog

    sampling_frequency = simpledialog.askfloat(
        "Sampling Frequency",
        "Enter Sampling Frequency (Hz):",
        minvalue=0.000001
    )

    if sampling_frequency is None:
        return

    # ==========================================
    # STEP 3: Apply DFT
    # ==========================================

    dft_result = original_signal.dft(sampling_frequency)

    actual_amplitude = dft_result["amplitudes"].tolist()
    actual_phase = dft_result["phases"].tolist()

    # ==========================================
    # STEP 4: Read expected DFT DOCX
    # ==========================================

    dft_path = filedialog.askopenfilename(
        title="Select Expected DFT DOCX",
        filetypes=[("Word Documents", "*.docx")]
    )

    if not dft_path:
        return

    expected_amplitude, expected_phase = (
        read_amplitude_phase_docx(dft_path)
    )

    # The supplied amplitude comparison function
    # also requires exact equality after its tolerance check.
    expected_amplitude_test = [
        round(value, 3) for value in expected_amplitude
    ]

    actual_amplitude_test = [
        round(value, 3) for value in actual_amplitude
    ]

    dft_amplitude_pass = SignalComapreAmplitude(
        expected_amplitude_test,
        actual_amplitude_test
    )

    dft_phase_pass = SignalComaprePhaseShift(
        expected_phase,
        actual_phase
    )

    print("\n========== DFT TEST ==========")

    print("Amplitude:", dft_amplitude_pass)
    print("Phase:", dft_phase_pass)

    # ==========================================
    # STEP 5: Read IDFT input DOCX
    # ==========================================

    idft_path = filedialog.askopenfilename(
        title="Select IDFT Input DOCX",
        filetypes=[("Word Documents", "*.docx")]
    )

    if not idft_path:
        return

    idft_amplitude, idft_phase = (
        read_amplitude_phase_docx(idft_path)
    )

    # ==========================================
    # STEP 6: Apply IDFT
    # ==========================================

    reconstructed_signal = Signal.idft_from_amplitude_phase(
        amplitudes=idft_amplitude,
        phases=idft_phase,
        name="IDFT Test Result"
    )

    # ==========================================
    # STEP 7: Compare reconstructed signal
    # with original TXT signal
    # ==========================================

    original_values = [
        round(float(value), 3)
        for value in original_signal.values
    ]

    reconstructed_values = [
        round(float(value), 3)
        for value in reconstructed_signal.values
    ]

    idft_pass = SignalComapreAmplitude(
        original_values,
        reconstructed_values
    )

    print("\n========== IDFT TEST ==========")

    print("Reconstructed Signal:", idft_pass)

    # ==========================================
    # FINAL RESULT
    # ==========================================

    print("\n========== FINAL RESULT ==========")

    if dft_amplitude_pass and dft_phase_pass and idft_pass:
        print("ALL TESTS PASSED")
    else:
        print("SOME TESTS FAILED")

    root.destroy()


if __name__ == "__main__":
    main()
