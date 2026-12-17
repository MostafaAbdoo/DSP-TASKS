import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, simpledialog

from dsp.reader import Reader
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from utils.plotting import Plotter
from dsp.signal import Signal

class DSPApp:

    def __init__(self, root):
        self.root = root
        self.root.title("DSP Signal Processing")
        self.root.geometry("1200x750")
        self.root.minsize(1000, 650)

        self.signals = []
        self.display_mode = tk.StringVar(value="Discrete")
        self.last_dft_result = None
        self.create_gui()

    def create_gui(self):

        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        menu_bar = tk.Menu(self.root)

        signal_generation_menu = tk.Menu(menu_bar, tearoff=0)
        signal_generation_menu.add_command(
            label="Sine Wave",
            command=self.open_sine_generation
        )
        signal_generation_menu.add_command(
            label="Cosine Wave",
            command=self.open_cosine_generation
        )

        menu_bar.add_cascade(
            label="Signal Generation",
            menu=signal_generation_menu
        )

        frequency_domain_menu = tk.Menu(menu_bar, tearoff=0)
        frequency_domain_menu.add_command(
            label="DFT",
            command=self.apply_dft
        )
        frequency_domain_menu.add_command(
            label="IDFT",
            command=self.apply_idft
        )
        menu_bar.add_cascade(
            label="Frequency Domain",
            menu=frequency_domain_menu
        )

        # ============================================================
        # LAB 7 - CORRELATION
        # ============================================================

        correlation_menu = tk.Menu(menu_bar, tearoff=0)
        correlation_menu.add_command(
            label="Direct Correlation",
            command=self.apply_correlation
        )
        correlation_menu.add_command(
            label="Time Delay",
            command=self.compute_time_delay
        )
        correlation_menu.add_command(
            label="Classify Signal",
            command=self.classify_signal
        )
        menu_bar.add_cascade(
            label="Correlation",
            menu=correlation_menu
        )

        self.root.config(menu=menu_bar)

        control_frame = ttk.Frame(self.root, padding=15)
        control_frame.grid(row=0, column=0, sticky="ns")

        title = ttk.Label(
            control_frame,
            text="DSP Signal Processing",
            font=("Arial", 16, "bold")
        )
        title.pack(pady=(0, 20))

        input_frame = ttk.LabelFrame(
            control_frame,
            text="Signal Input",
            padding=10
        )
        input_frame.pack(fill="x", pady=5)

        self.load_button = ttk.Button(
            input_frame,
            text="Load Signal",
            command=self.load_signal
        )
        self.load_button.pack(fill="x", pady=4)

        self.load_multiple_button = ttk.Button(
            input_frame,
            text="Load Multiple Signals",
            command=self.load_multiple_signals
        )
        self.load_multiple_button.pack(fill="x", pady=4)

        ttk.Label(input_frame, text="Loaded Signals:").pack(
            anchor="w",
            pady=(10, 3)
        )

        self.signal_listbox = tk.Listbox(
            input_frame,
            height=7,
            width=28,
            selectmode=tk.EXTENDED
        )
        self.signal_listbox.pack(fill="x")

        display_frame = ttk.LabelFrame(
            control_frame,
            text="Display Representation",
            padding=10
        )
        display_frame.pack(fill="x", pady=10)

        self.discrete_radio = ttk.Radiobutton(
            display_frame,
            text="Discrete",
            variable=self.display_mode,
            value="Discrete"
        )
        self.discrete_radio.pack(anchor="w", pady=2)

        self.continuous_radio = ttk.Radiobutton(
            display_frame,
            text="Continuous",
            variable=self.display_mode,
            value="Continuous"
        )
        self.continuous_radio.pack(anchor="w", pady=2)

        operations_frame = ttk.LabelFrame(
            control_frame,
            text="Operations",
            padding=10
        )
        operations_frame.pack(fill="x", pady=10)

        self.display_button = ttk.Button(
            operations_frame,
            text="Display Selected Signal",
            command=self.display_signal
        )
        self.display_button.pack(fill="x", pady=3)

        self.add_button = ttk.Button(
            operations_frame,
            text="Add Signals",
            command=self.add_signals
        )
        self.add_button.pack(fill="x", pady=3)

        ttk.Label(operations_frame, text="Constant:").pack(
            anchor="w",
            pady=(10, 2)
        )

        self.constant_entry = ttk.Entry(operations_frame)
        self.constant_entry.pack(fill="x")

        self.multiply_button = ttk.Button(
            operations_frame,
            text="Multiply Signal",
            command=self.multiply_signal
        )
        self.multiply_button.pack(fill="x", pady=3)

        self.subtract_button = ttk.Button(
            operations_frame,
            text="Subtract Signals",
            command=self.subtract_signals
        )
        self.subtract_button.pack(fill="x", pady=3)

        ttk.Label(operations_frame, text="Shift (k):").pack(
            anchor="w",
            pady=(10, 2)
        )

        self.shift_entry = ttk.Entry(operations_frame)
        self.shift_entry.pack(fill="x")

        self.shift_button = ttk.Button(
            operations_frame,
            text="Delay / Advance",
            command=self.shift_signal
        )
        self.shift_button.pack(fill="x", pady=3)

        self.fold_button = ttk.Button(
            operations_frame,
            text="Fold Signal",
            command=self.fold_signal
        )
        self.fold_button.pack(fill="x", pady=3)

        self.quantize_button = ttk.Button(
            operations_frame,
            text="Quantize Signal",
            command=self.open_quantization_window
        )
        self.quantize_button.pack(fill="x", pady=3)

        # ============================================================
        # TASK 4 - MOVING AVERAGE, DERIVATIVES, AND CONVOLUTION
        # ============================================================

        self.moving_average_button = ttk.Button(
            operations_frame,
            text="Moving Average",
            command=self.apply_moving_average
        )
        self.moving_average_button.pack(fill="x", pady=3)

        self.first_derivative_button = ttk.Button(
            operations_frame,
            text="First Derivative",
            command=self.apply_first_derivative
        )
        self.first_derivative_button.pack(fill="x", pady=3)

        self.second_derivative_button = ttk.Button(
            operations_frame,
            text="Second Derivative",
            command=self.apply_second_derivative
        )
        self.second_derivative_button.pack(fill="x", pady=3)

        self.convolution_button = ttk.Button(
            operations_frame,
            text="Convolve Signals",
            command=self.apply_convolution
        )
        self.convolution_button.pack(fill="x", pady=3)

        self.clear_button = ttk.Button(
            control_frame,
            text="Clear Plot",
            command=self.clear_plot
        )
        self.clear_button.pack(fill="x", pady=(15, 5))

        self.exit_button = ttk.Button(
            control_frame,
            text="Exit",
            command=self.root.destroy
        )
        self.exit_button.pack(fill="x")

        plot_frame = ttk.Frame(self.root, padding=10)
        plot_frame.grid(row=0, column=1, sticky="nsew")
        plot_frame.rowconfigure(0, weight=1)
        plot_frame.columnconfigure(0, weight=1)

        self.figure = Figure(figsize=(8, 6), dpi=100)
        self.ax = self.figure.add_subplot(111)

        self.ax.set_title("Signal")
        self.ax.set_xlabel("n")
        self.ax.set_ylabel("Amplitude")
        self.ax.grid(True)

        self.canvas = FigureCanvasTkAgg(self.figure, master=plot_frame)
        self.canvas.get_tk_widget().grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    def ensure_signal_axes(self):
        """ Restores a single time-domain subplot if figure had multiple axes."""
        if len(self.figure.axes) != 1:
            self.figure.clear()
            self.ax = self.figure.add_subplot(111)
        else:
            self.ax = self.figure.axes[0]

    def plot_time_signal(self, signal, title=None):
        self.ensure_signal_axes()
        Plotter.plot_signal(
            ax=self.ax,
            canvas=self.canvas,
            signal=signal,
            title=title or signal.name,
            signal_type=self.display_mode.get()
        )

    def _read_signal_from_path(self, file_path):
        # Supports DSP header format and plain value-per-line format.
        try:
            with open(file_path, "r", encoding="utf-8-sig") as file:
                raw_lines = file.readlines()
        except UnicodeDecodeError:
            with open(file_path, "r", encoding="latin-1") as file:
                raw_lines = file.readlines()

        lines = [line.strip() for line in raw_lines if line.strip()]

        if not lines:
            raise ValueError(f"Signal file is empty: {file_path}")

        # Standard DSP format: signal_type, is_periodic, N, then index value pairs.
        if len(lines) >= 3 and lines[0] in ("0", "1") and lines[1] in ("0", "1"):
            try:
                n = int(float(lines[2]))
            except ValueError:
                n = len(lines) - 3

            indices = []
            values = []

            for line in lines[3:3 + n]:
                parts = line.split()
                try:
                    if len(parts) >= 2:
                        indices.append(float(parts[0]))
                        values.append(float(parts[1]))
                    elif len(parts) == 1:
                        indices.append(len(indices))
                        values.append(float(parts[0]))
                except ValueError:
                    continue

            name = os.path.basename(file_path)
            return Signal(indices, values, name=name)

        # Plain format: one value per line.
        values = []
        for line in lines:
            parts = line.split()
            if not parts:
                continue
            try:
                values.append(float(parts[-1]))
            except ValueError:
                continue

        indices = list(range(len(values)))
        name = os.path.basename(file_path)
        return Signal(indices, values, name=name)

    # ================================================================
    # TASK 1 - LOAD SIGNAL
    # ================================================================

    def load_signal(self):

        file_path = filedialog.askopenfilename(
            title="Select Signal File",
            filetypes=[
                ("Text Files", "*.txt"),
                ("All Files", "*.*")
            ]
        )

        if not file_path:
            return

        try:
            signal = Reader.read_signal(file_path)
            if not signal.values:
                signal = self._read_signal_from_path(file_path)
        except Exception:
            try:
                signal = self._read_signal_from_path(file_path)
            except Exception as error:
                messagebox.showerror("Load Error", str(error))
                return

        self.signals.append(signal)
        self.signal_listbox.insert(tk.END, signal.name)

    # ================================================================
    # TASK 1 - LOAD MULTIPLE SIGNALS
    # ================================================================

    def load_multiple_signals(self):

        file_paths = filedialog.askopenfilenames(
            title="Select Signal Files",
            filetypes=[
                ("Text Files", "*.txt"),
                ("All Files", "*.*")
            ]
        )

        if not file_paths:
            return

        for file_path in file_paths:
            try:
                signal = Reader.read_signal(file_path)
                if not signal.values:
                    signal = self._read_signal_from_path(file_path)
            except Exception:
                try:
                    signal = self._read_signal_from_path(file_path)
                except Exception as error:
                    messagebox.showerror(
                        "Load Error",
                        f"Could not load:\n{file_path}\n\n{error}"
                    )
                    continue

            self.signals.append(signal)
            self.signal_listbox.insert(tk.END, signal.name)

    # ================================================================
    # TASK 1 + TASK 2 - DISPLAY SIGNAL
    # ================================================================

    def display_signal(self):

        selected_indices = self.signal_listbox.curselection()

        if not selected_indices:
            messagebox.showwarning(
                "No Selection",
                "Please select one or two signals."
            )
            return

        if len(selected_indices) > 2:
            messagebox.showwarning(
                "Too Many Signals",
                "Please select a maximum of two signals."
            )
            return

        selected_signals = [
            self.signals[index] for index in selected_indices
        ]

        self.ax.clear()

        for signal in selected_signals:
            Plotter.plot_signal(
                ax=self.ax,
                canvas=self.canvas,
                signal=signal,
                title="Signals",
                signal_type=self.display_mode.get(),
                clear=False
            )

        self.ax.set_title("Signal")
        self.ax.set_xlabel("n")
        self.ax.set_ylabel("Amplitude")
        self.ax.grid(True)
        self.ax.legend()
        self.canvas.draw()

    # ================================================================
    # TASK 1 - ADD SIGNALS
    # ================================================================

    def add_signals(self):

        selected_indices = self.signal_listbox.curselection()

        if len(selected_indices) < 2:
            messagebox.showwarning(
                "Insufficient Selection",
                "Please select at least two signals to add."
            )
            return

        result_signal = self.signals[selected_indices[0]]

        for idx in selected_indices[1:]:
            result_signal = result_signal.addition(self.signals[idx])

        self.signals.append(result_signal)
        self.signal_listbox.insert(tk.END, result_signal.name)

        Plotter.plot_signal(
            ax=self.ax,
            canvas=self.canvas,
            signal=result_signal,
            title=result_signal.name,
            signal_type=self.display_mode.get()
        )

    # ================================================================
    # TASK 1 - MULTIPLY SIGNAL
    # ================================================================

    def multiply_signal(self):

        selected_indices = self.signal_listbox.curselection()

        if not selected_indices:
            messagebox.showwarning(
                "No Selection",
                "Please select a signal to multiply."
            )
            return

        try:
            constant = float(self.constant_entry.get())
        except ValueError:
            messagebox.showwarning(
                "Invalid Constant",
                "Please enter a valid numeric constant."
            )
            return

        result_signal = self.signals[selected_indices[0]].multiply(constant)

        self.signals.append(result_signal)
        self.signal_listbox.insert(tk.END, result_signal.name)

        Plotter.plot_signal(
            ax=self.ax,
            canvas=self.canvas,
            signal=result_signal,
            title=result_signal.name,
            signal_type=self.display_mode.get()
        )

    # ================================================================
    # TASK 1 - SUBTRACT SIGNALS
    # ================================================================

    def subtract_signals(self):

        selected_indices = self.signal_listbox.curselection()

        if len(selected_indices) < 2:
            messagebox.showwarning(
                "Insufficient Selection",
                "Please select two signals to subtract."
            )
            return

        sig1 = self.signals[selected_indices[0]]
        sig2 = self.signals[selected_indices[1]]

        result_signal = sig1.substract(sig2)

        self.signals.append(result_signal)
        self.signal_listbox.insert(tk.END, result_signal.name)

        Plotter.plot_signal(
            ax=self.ax,
            canvas=self.canvas,
            signal=result_signal,
            title=result_signal.name,
            signal_type=self.display_mode.get()
        )

    # ================================================================
    # TASK 1 - SHIFT SIGNAL
    # ================================================================

    def shift_signal(self):

        selected_indices = self.signal_listbox.curselection()

        if not selected_indices:
            messagebox.showwarning(
                "No Selection",
                "Please select a signal to shift."
            )
            return

        try:
            k = int(self.shift_entry.get())
        except ValueError:
            messagebox.showwarning(
                "Invalid Shift",
                "Please enter a valid integer for shift k."
            )
            return

        result_signal = self.signals[selected_indices[0]].shift_signal(k)

        self.signals.append(result_signal)
        self.signal_listbox.insert(tk.END, result_signal.name)

        Plotter.plot_signal(
            ax=self.ax,
            canvas=self.canvas,
            signal=result_signal,
            title=result_signal.name,
            signal_type=self.display_mode.get()
        )

    # ================================================================
    # TASK 1 - FOLD SIGNAL
    # ================================================================

    def fold_signal(self):

        selected_indices = self.signal_listbox.curselection()

        if not selected_indices:
            messagebox.showwarning(
                "No Selection",
                "Please select a signal to fold."
            )
            return

        result_signal = self.signals[selected_indices[0]].fold()

        self.signals.append(result_signal)
        self.signal_listbox.insert(tk.END, result_signal.name)

        Plotter.plot_signal(
            ax=self.ax,
            canvas=self.canvas,
            signal=result_signal,
            title=result_signal.name,
            signal_type=self.display_mode.get()
        )

    # ================================================================
    # TASK 2 - SIGNAL GENERATION
    # ================================================================

    def open_sine_generation(self):
        self.open_generation_window("Sine")

    def open_cosine_generation(self):
        self.open_generation_window("Cosine")

    def open_generation_window(self, signal_type):

        window = tk.Toplevel(self.root)
        window.title(f"Generate {signal_type} Wave")
        window.geometry("400x500")
        window.resizable(False, False)

        ttk.Label(
            window,
            text="Signal Generation",
            font=("Arial", 15, "bold")
        ).pack(pady=(15, 5))

        type_frame = ttk.LabelFrame(
            window,
            text="Signal Type",
            padding=10
        )
        type_frame.pack(fill="x", padx=20, pady=10)

        signal_type_var = tk.StringVar(value=signal_type)

        ttk.Radiobutton(
            type_frame,
            text="Sine",
            variable=signal_type_var,
            value="Sine"
        ).pack(side="left", padx=30)

        ttk.Radiobutton(
            type_frame,
            text="Cosine",
            variable=signal_type_var,
            value="Cosine"
        ).pack(side="left", padx=30)

        ttk.Label(window, text="Amplitude (A):").pack(
            anchor="w",
            padx=20,
            pady=(10, 3)
        )
        amplitude_entry = ttk.Entry(window)
        amplitude_entry.pack(fill="x", padx=20)

        ttk.Label(
            window,
            text="Phase Shift (θ) in radians:"
        ).pack(anchor="w", padx=20, pady=(10, 3))
        phase_entry = ttk.Entry(window)
        phase_entry.pack(fill="x", padx=20)

        ttk.Label(
            window,
            text="Analog Frequency (F) Hz:"
        ).pack(anchor="w", padx=20, pady=(10, 3))
        frequency_entry = ttk.Entry(window)
        frequency_entry.pack(fill="x", padx=20)

        ttk.Label(
            window,
            text="Sampling Frequency (Fs) Hz:"
        ).pack(anchor="w", padx=20, pady=(10, 3))
        sampling_frequency_entry = ttk.Entry(window)
        sampling_frequency_entry.pack(fill="x", padx=20)

        def generate():

            try:
                a = float(amplitude_entry.get())
                theta = float(phase_entry.get())
                f = float(frequency_entry.get())
                fs = float(sampling_frequency_entry.get())
            except ValueError:
                messagebox.showerror(
                    "Invalid Input",
                    "Please enter valid numeric values."
                )
                return

            if f < 0 or fs <= 0:
                messagebox.showerror(
                    "Invalid Frequency",
                    "Frequency must be non-negative and sampling frequency must be positive."
                )
                return

            if fs < 2 * f:
                messagebox.showerror(
                    "Sampling Theorem Violation",
                    "Sampling frequency Fs must be at least twice the analog frequency F."
                )
                return

            selected_type = signal_type_var.get()

            if selected_type == "Sine":
                signal = Signal.sine_signal(
                    amplitude=a,
                    phase=theta,
                    frequency=f,
                    sampling_frequency=fs,
                    duration=1
                )
            else:
                signal = Signal.cosine_signal(
                    amplitude=a,
                    phase=theta,
                    frequency=f,
                    sampling_frequency=fs,
                    duration=1
                )

            self.signals.append(signal)
            self.signal_listbox.insert(tk.END, signal.name)

            Plotter.plot_signal(
                ax=self.ax,
                canvas=self.canvas,
                signal=signal,
                title=signal.name,
                signal_type=self.display_mode.get()
            )

            window.destroy()

        ttk.Button(
            window,
            text="Generate",
            command=generate
        ).pack(pady=25)

    # ================================================================
    # TASK 4 - MOVING AVERAGE
    # ================================================================

    def apply_moving_average(self):
        selected_indices = self.signal_listbox.curselection()

        if not selected_indices:
            messagebox.showwarning(
                "No Selection",
                "Please select a signal."
            )
            return

        input_signal = self.signals[selected_indices[0]]

        window_size = simpledialog.askinteger(
            "Moving Average",
            "Enter the number of points in the averaging window:",
            parent=self.root,
            minvalue=1
        )

        if window_size is None:
            return

        try:
            result_signal = input_signal.moving_average(window_size)
        except ValueError as error:
            messagebox.showerror("Invalid Window Size", str(error))
            return

        self.signals.append(result_signal)
        self.signal_listbox.insert(tk.END, result_signal.name)

        Plotter.plot_signal(
            ax=self.ax,
            canvas=self.canvas,
            signal=result_signal,
            title=result_signal.name,
            signal_type=self.display_mode.get()
        )

    # ================================================================
    # TASK 4 - FIRST DERIVATIVE
    # ================================================================

    def apply_first_derivative(self):
        selected_indices = self.signal_listbox.curselection()

        if not selected_indices:
            messagebox.showwarning(
                "No Selection",
                "Please select a signal."
            )
            return

        input_signal = self.signals[selected_indices[0]]

        result_signal = input_signal.first_derivative()

        self.signals.append(result_signal)
        self.signal_listbox.insert(tk.END, result_signal.name)

        Plotter.plot_signal(
            ax=self.ax,
            canvas=self.canvas,
            signal=result_signal,
            title=result_signal.name,
            signal_type=self.display_mode.get()
        )

    # ================================================================
    # TASK 4 - SECOND DERIVATIVE
    # ================================================================

    def apply_second_derivative(self):

        selected_indices = self.signal_listbox.curselection()

        if not selected_indices:
            messagebox.showwarning(
                "No Selection",
                "Please select a signal."
            )
            return

        input_signal = self.signals[selected_indices[0]]

        result_signal = input_signal.second_derivative()

        self.signals.append(result_signal)
        self.signal_listbox.insert(tk.END, result_signal.name)

        Plotter.plot_signal(
            ax=self.ax,
            canvas=self.canvas,
            signal=result_signal,
            title=result_signal.name,
            signal_type=self.display_mode.get()
        )

    # ================================================================
    # TASK 4 - CONVOLUTION
    # ================================================================

    def apply_convolution(self):

        selected_indices = self.signal_listbox.curselection()

        if len(selected_indices) != 2:
            messagebox.showwarning(
                "Invalid Selection",
                "Please select exactly two signals to convolve."
            )
            return

        signal1 = self.signals[selected_indices[0]]
        signal2 = self.signals[selected_indices[1]]

        result_signal = signal1.convolution(signal2)

        self.signals.append(result_signal)
        self.signal_listbox.insert(tk.END, result_signal.name)

        Plotter.plot_signal(
            ax=self.ax,
            canvas=self.canvas,
            signal=result_signal,
            title=result_signal.name,
            signal_type=self.display_mode.get()
        )

    # ================================================================
    # TASK 3 - QUANTIZATION
    # ================================================================

    def open_quantization_window(self):

        selected_indices = self.signal_listbox.curselection()

        if not selected_indices:
            messagebox.showwarning(
                "No Selection",
                "Please select a signal to quantize."
            )
            return

        input_signal = self.signals[selected_indices[0]]

        window = tk.Toplevel(self.root)
        window.title("Signal Quantization")
        window.geometry("380x280")
        window.minsize(350, 250)

        container = ttk.Frame(window, padding=15)
        container.pack(fill="both", expand=True)

        ttk.Label(
            container,
            text="Quantization Settings",
            font=("Arial", 14, "bold")
        ).pack(pady=(0, 10))

        mode_var = tk.StringVar(value="Levels")

        mode_frame = ttk.Frame(container)
        mode_frame.pack(fill="x", pady=5)

        ttk.Radiobutton(
            mode_frame,
            text="Levels (L)",
            variable=mode_var,
            value="Levels"
        ).pack(side="left", padx=20)

        ttk.Radiobutton(
            mode_frame,
            text="Bits (b)",
            variable=mode_var,
            value="Bits"
        ).pack(side="left", padx=20)

        ttk.Label(container, text="Enter Value:").pack(
            anchor="w",
            pady=(10, 2)
        )

        val_entry = ttk.Entry(container)
        val_entry.pack(fill="x", pady=2)
        val_entry.focus_set()

        def process_quantization():

            try:
                val = int(val_entry.get())
                if val <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Invalid Input",
                    "Please enter a positive integer."
                )
                return

            try:
                if mode_var.get() == "Levels":
                    q_sig, err_sig, encodings = input_signal.quantize(
                        num_levels=val
                    )
                else:
                    q_sig, err_sig, encodings = input_signal.quantize(
                        num_bits=val
                    )
            except (ValueError, ZeroDivisionError) as error:
                messagebox.showerror("Quantization Error", str(error))
                return

            self.signals.extend([q_sig, err_sig])
            self.signal_listbox.insert(tk.END, q_sig.name)
            self.signal_listbox.insert(tk.END, err_sig.name)

            self.ax.clear()

            Plotter.plot_signal(
                self.ax,
                self.canvas,
                q_sig,
                title="Quantization Results",
                signal_type=self.display_mode.get(),
                clear=False
            )
            Plotter.plot_signal(
                self.ax,
                self.canvas,
                err_sig,
                title="Quantization Results",
                signal_type=self.display_mode.get(),
                clear=False
            )

            self.ax.set_title("Quantization Results")
            self.ax.set_xlabel("n")
            self.ax.set_ylabel("Amplitude")
            self.ax.grid(True)
            self.ax.legend()
            self.canvas.draw()

            enc_win = tk.Toplevel(self.root)
            enc_win.title("Encoded Signal & Quantized Details")
            enc_win.geometry("500x350")

            text_frame = ttk.Frame(enc_win)
            text_frame.pack(fill="both", expand=True, padx=10, pady=10)

            text_area = tk.Text(text_frame, wrap="none")
            text_area.pack(side="left", fill="both", expand=True)

            scrollbar = ttk.Scrollbar(
                text_frame,
                orient="vertical",
                command=text_area.yview
            )
            scrollbar.pack(side="right", fill="y")
            text_area.configure(yscrollcommand=scrollbar.set)

            text_area.insert(
                tk.END,
                f"{'Index':<12}\t{'Encoded':<10}\t{'Quantized':<12}\t{'Error':<12}\n"
            )
            text_area.insert(tk.END, "-" * 55 + "\n")

            for idx, enc, q_val, err_val in zip(
                q_sig.indices,
                encodings,
                q_sig.values,
                err_sig.values
            ):
                text_area.insert(
                    tk.END,
                    f"{idx:<12.3f}\t{enc:<10}\t{q_val:<12.3f}\t{err_val:<12.3f}\n"
                )

            window.destroy()

        val_entry.bind(
            "<Return>",
            lambda event: process_quantization()
        )

        ttk.Button(
            window,
            text="Quantize",
            command=process_quantization
        ).pack(pady=15)

    # ================================================================
    # TASK 5 - DFT & IDFT
    # ================================================================

    def apply_dft(self):
        selected_indices = self.signal_listbox.curselection()

        if not selected_indices:
            messagebox.showwarning(
                "No Selection",
                "Please select a signal to apply DFT."
            )
            return

        input_signal = self.signals[selected_indices[0]]
        sampling_freq = simpledialog.askfloat(
            "Sampling Frequency",
            "Enter the sampling frequency (Fs) in Hz:",
            parent=self.root,
            minvalue=1e-9
        )
        if sampling_freq is None:
            return
        try:
            dft_data = input_signal.dft(sampling_freq)
        except ValueError as error:
            messagebox.showerror("DFT Error", str(error))
            return

        self.last_dft_result = {
            "spectrum": dft_data["result"],
            "indices": list(input_signal.indices),
            "source_name": input_signal.name,
            "sampling_frequency": dft_data["sampling_frequency"],
        }

        freqs = dft_data["frequencies"]
        amp_signal = Signal(
            indices=freqs,
            values=dft_data["amplitudes"],
            name=f"|X(F)| ({input_signal.name})"
        )
        phase_signal = Signal(
            indices=freqs,
            values=dft_data["phases"],
            name=f" degree X(F) ({input_signal.name})"
        )

        self.figure.clear()
        ax_amp = self.figure.add_subplot(211)
        ax_phase = self.figure.add_subplot(212)

        Plotter.plot_signal(
            ax=ax_amp,
            canvas=self.canvas,
            signal=amp_signal,
            title=f"Frequency vs. Amplitude (Fs = {sampling_freq} Hz)",
            xlabel="Frequency (Hz)",
            ylabel="Amplitude",
            signal_type=self.display_mode.get(),
            clear=False
        )
        Plotter.plot_signal(
            ax=ax_phase,
            canvas=self.canvas,
            signal=phase_signal,
            title=f"Frequency vs. Phase (Fs = {sampling_freq} Hz)",
            xlabel="Frequency (Hz)",
            ylabel="Phase (rad)",
            signal_type=self.display_mode.get(),
            clear=False
        )

        self.figure.tight_layout()
        self.canvas.draw()

    def apply_idft(self):

        file_path = filedialog.askopenfilename(
            title="Select Amplitude and Phase File",
            filetypes=[("Word Documents", "*.docx")]
        )
        if not file_path:
            return

        try:
            amplitudes, phases = Reader.read_amplitude_phases_docx(file_path)

            reconstructed_signal = Signal.idft_from_amplitude_phase(
                amplitudes=amplitudes,
                phases=phases,
                name="IDFT Reconstructed Signal"
            )
        except Exception as error:
            messagebox.showerror("IDFT Error", str(error))
            return

        self.signals.append(reconstructed_signal)
        self.signal_listbox.insert(tk.END, reconstructed_signal.name)
        self.plot_time_signal(reconstructed_signal)
        messagebox.showinfo("IDFT Completed", "Signal reconstructed successfully")

    # ================================================================
    # LAB 7 - CORRELATION
    # ================================================================

    def apply_correlation(self):
        selected_indices = self.signal_listbox.curselection()

        if len(selected_indices) != 2:
            messagebox.showwarning(
                "Invalid Selection",
                "Please select exactly two signals to correlate."
            )
            return

        signal1 = self.signals[selected_indices[0]]
        signal2 = self.signals[selected_indices[1]]

        try:
            result_signal = signal1.correlation(signal2)
        except ValueError as error:
            messagebox.showerror("Correlation Error", str(error))
            return

        self.signals.append(result_signal)
        self.signal_listbox.insert(tk.END, result_signal.name)

        self.plot_time_signal(result_signal)

    def compute_time_delay(self):
        selected_indices = self.signal_listbox.curselection()

        if len(selected_indices) != 2:
            messagebox.showwarning(
                "Invalid Selection",
                "Please select exactly two signals."
            )
            return

        signal1 = self.signals[selected_indices[0]]
        signal2 = self.signals[selected_indices[1]]

        fs = simpledialog.askfloat(
            "Sampling Frequency",
            "Enter sampling frequency (Fs) in Hz:",
            parent=self.root,
            minvalue=1e-9
        )
        if fs is None:
            return

        try:
            delay, lag, corr_signal = signal1.time_delay(signal2, fs)
        except ValueError as error:
            messagebox.showerror("Correlation Error", str(error))
            return

        self.signals.append(corr_signal)
        self.signal_listbox.insert(tk.END, corr_signal.name)
        self.plot_time_signal(corr_signal)

        messagebox.showinfo(
            "Time Delay",
            f"Lag (j) = {lag}\n"
            f"Fs = {fs} Hz\n"
            f"Time Delay = {lag} / {fs} = {delay} seconds"
        )

    def _classify_by_correlation(self, test_signal, class_a_files, class_b_files):
        if not class_a_files:
            raise ValueError("No Class A signal files were selected.")
        if not class_b_files:
            raise ValueError("No Class B signal files were selected.")

        def avg_max_corr(file_paths):
            max_values = []
            last_error = None

            for file_path in sorted(file_paths):
                try:
                    template_signal = self._read_signal_from_path(file_path)
                except Exception as error:
                    last_error = error
                    continue

                if not template_signal.values:
                    continue

                try:
                    max_values.append(
                        test_signal.max_correlation(template_signal)
                    )
                except Exception as error:
                    last_error = error
                    continue

            if not max_values:
                if last_error is not None:
                    raise ValueError(
                        f"No valid signal files could be read. Last error: {last_error}"
                    )
                raise ValueError("No valid signal files could be read.")

            return sum(max_values) / len(max_values)

        avg_a = avg_max_corr(class_a_files)
        avg_b = avg_max_corr(class_b_files)

        if avg_a >= avg_b:
            result = "Class A"
        else:
            result = "Class B"

        return avg_a, avg_b, result

    def classify_signal(self):
        selected_indices = self.signal_listbox.curselection()

        if len(selected_indices) != 1:
            messagebox.showwarning(
                "No Selection",
                "Please select one test signal to classify."
            )
            return

        test_signal = self.signals[selected_indices[0]]

        class_a_files = filedialog.askopenfilenames(
            title="Select Class A Signal Files",
            filetypes=[
                ("Text Files", "*.txt"),
                ("All Files", "*.*")
            ]
        )
        if not class_a_files:
            return

        class_b_files = filedialog.askopenfilenames(
            title="Select Class B Signal Files",
            filetypes=[
                ("Text Files", "*.txt"),
                ("All Files", "*.*")
            ]
        )
        if not class_b_files:
            return

        try:
            avg_a, avg_b, result = self._classify_by_correlation(
                test_signal,
                class_a_files,
                class_b_files
            )
        except Exception as error:
            messagebox.showerror("Classification Error", str(error))
            return

        messagebox.showinfo(
            "Classification Result",
            f"Average max correlation (Class A): {avg_a:.6f}\n"
            f"Average max correlation (Class B): {avg_b:.6f}\n\n"
            f"Result: The signal belongs to {result}."
        )

    # ================================================================

    # CLEAR PLOT
    # ================================================================

    def clear_plot(self):

        self.ax.clear()
        self.ax.set_title("Signal")
        self.ax.set_xlabel("n")
        self.ax.set_ylabel("Amplitude")
        self.ax.grid(True)
        self.canvas.draw()