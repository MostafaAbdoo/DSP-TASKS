import numpy as np


class Signal:

    def __init__(self, indices, values, name="Signal"):
        self.indices = list(indices)
        self.values = list(values)
        self.name = name

    # ================================================================
    # TASK 1 - BASIC SIGNAL OPERATIONS
    # ================================================================

    def addition(self, other_signal):
        # Align both signals using the union of their indices.
        combined = {}

        for idx, val in zip(self.indices, self.values):
            combined[idx] = combined.get(idx, 0.0) + val

        for idx, val in zip(other_signal.indices, other_signal.values):
            combined[idx] = combined.get(idx, 0.0) + val

        sorted_indices = sorted(combined.keys())
        new_values = [combined[i] for i in sorted_indices]

        return Signal(
            indices=sorted_indices,
            values=new_values,
            name=f"({self.name} + {other_signal.name})"
        )

    def multiply(self, constant):
        new_values = [value * constant for value in self.values]

        return Signal(
            indices=self.indices,
            values=new_values,
            name=f"({self.name} * {constant})"
        )

    def substract(self, other_signal):
        # Subtracting is adding the negated signal.
        negated = other_signal.multiply(-1)
        res = self.addition(negated)
        res.name = f"({self.name} - {other_signal.name})"
        return res

    def shift_signal(self, k):
        # Delay (k > 0) shifts right; advance (k < 0) shifts left.
        shifted_indices = [index + k for index in self.indices]

        return Signal(
            indices=shifted_indices,
            values=self.values,
            name=f"Shifted({self.name}, {k})"
        )

    def fold(self):
        # Fold negates the indices: x(-n).
        # Reverse both lists to keep the resulting indices sorted.
        folded_indices = [-index for index in reversed(self.indices)]
        folded_values = list(reversed(self.values))

        return Signal(
            indices=folded_indices,
            values=folded_values,
            name=f"Folded({self.name})"
        )

    # ================================================================
    # TASK 2 - SINE GENERATION
    # ================================================================

    @staticmethod
    def sine_signal(amplitude, phase, frequency, sampling_frequency, duration):

        t = np.arange(
            0,
            duration,
            1 / sampling_frequency
        )

        values = amplitude * np.sin(
            2 * np.pi * frequency * t + phase
        )

        return Signal(
            indices=t,
            values=values,
            name=f"Sine({frequency}Hz)"
        )

    # ================================================================
    # TASK 2 - COSINE GENERATION
    # ================================================================

    @staticmethod
    def cosine_signal(amplitude, phase, frequency, sampling_frequency, duration):

        t = np.arange(
            0,
            duration,
            1 / sampling_frequency
        )

        values = amplitude * np.cos(
            2 * np.pi * frequency * t + phase
        )

        return Signal(
            indices=t,
            values=values,
            name=f"Cosine({frequency}Hz)"
        )

    # ================================================================
    # TASK 3 - QUANTIZATION
    # ================================================================

    def quantize(self, num_levels=None, num_bits=None):
        # Input: number of levels or number of bits.
        # Output: quantized signal, error signal, and encoded values.

        if num_levels is None and num_bits is None:
            raise ValueError("Must enter a number.")

        if num_bits is not None:
            if num_bits <= 0:
                raise ValueError("Number of bits must be positive.")
            num_levels = 2 ** num_bits
        else:
            if num_levels <= 0:
                raise ValueError("Number of levels must be positive.")
            num_bits = int(np.ceil(np.log2(num_levels)))

        if not self.values:
            raise ValueError("Cannot quantize an empty signal.")

        min_value = min(self.values)
        max_value = max(self.values)

        # Avoid division by zero for a constant-valued signal.
        if max_value == min_value:
            quantized_values = [min_value] * len(self.values)
            error_values = [0.0] * len(self.values)
            encoded_values = [
                format(0, f"0{num_bits}b") for _ in self.values
            ]

            quantized_signal = Signal(
                self.indices,
                quantized_values,
                name=f"Quantized({self.name},L={num_levels})"
            )
            error_signal = Signal(
                self.indices,
                error_values,
                name=f"Quantization Error({self.name})"
            )
            return quantized_signal, error_signal, encoded_values

        delta = (max_value - min_value) / num_levels

        quantized_values = []
        error_values = []
        encoded_values = []

        for x in self.values:
            # Determine the interval index.
            if x == max_value:
                level_idx = num_levels - 1
            else:
                level_idx = int((x - min_value) / delta)

            # Use the midpoint of the selected interval.
            q_value = min_value + (level_idx + 0.5) * delta

            quantized_values.append(q_value)
            error_values.append(q_value - x)

            # Convert the interval index to a zero-padded binary code.
            binary_code = format(level_idx, f"0{num_bits}b")
            encoded_values.append(binary_code)

        quantized_signal = Signal(
            self.indices,
            quantized_values,
            name=f"Quantized({self.name},L={num_levels})"
        )

        error_signal = Signal(
            self.indices,
            error_values,
            name=f"Quantization Error({self.name})"
        )

        return quantized_signal, error_signal, encoded_values

    # ================================================================
    # TASK 4 - MOVING AVERAGE
    # ================================================================

    def moving_average(self, window_size):
        if window_size <= 0:
            raise ValueError("Window size must be positive.")

        if window_size > len(self.values):
            raise ValueError(
                "Window size cannot exceed the number of signal samples."
            )

        averaged_values = []

        for i in range(len(self.values) - window_size + 1):
            window = self.values[i:i + window_size]

            average = sum(window) / window_size
            averaged_values.append(average)

        averaged_indices = self.indices[:len(averaged_values)]

        return Signal(
            averaged_indices,
            averaged_values,
            name=f"Moving Average ({self.name}, W={window_size})"
        )

    # ================================================================
    # TASK 4 - FIRST DERIVATIVE
    # ================================================================

    def first_derivative(self):
        # y(n) = x(n+1) - x(n)

        derivative_values = []
        derivative_indices = []

        for i in range(len(self.values) - 1):
            result = self.values[i + 1] - self.values[i]

            derivative_values.append(result)
            derivative_indices.append(self.indices[i])

        return Signal(
            derivative_indices,
            derivative_values,
            name=f"First Derivative ({self.name})"
        )

    # ================================================================
    # TASK 4 - SECOND DERIVATIVE
    # ================================================================

    def second_derivative(self):
        # y(n) = x(n+2) - 2*x(n+1) + x(n)

        derivative_values = []
        derivative_indices = []

        for i in range(len(self.values) - 2):
            result = (
                self.values[i + 2]
                - 2 * self.values[i + 1]
                + self.values[i]
            )

            derivative_values.append(result)
            derivative_indices.append(self.indices[i])

        return Signal(
            derivative_indices,
            derivative_values,
            name=f"Second Derivative ({self.name})"
        )

    # ================================================================
    # TASK 4 - CONVOLUTION
    # ================================================================

    def convolution(self, other_signal):
        len1 = len(self.values)
        len2 = len(other_signal.values)

        if len1 == 0 or len2 == 0:
            raise ValueError("Cannot convolve an empty signal.")

        output_length = len1 + len2 - 1

        # initialize the output with zeros.
        result_values = [0.0] * output_length

        for i in range(len1):
            for j in range(len2):
                result_values[i + j] += (
                    self.values[i] * other_signal.values[j]
                )

        start_index = self.indices[0] + other_signal.indices[0]


        result_indices = [
            start_index + i for i in range(output_length)
        ]

        return Signal(
            result_indices,
            result_values,
            name=f"Convolution ({self.name}, {other_signal.name})"
        )