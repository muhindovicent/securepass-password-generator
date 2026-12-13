"""Passphrase generator view for SecurePass."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from securepass.core.passphrase import PassphraseGenerator
from securepass.ui.components import StatusBanner


class PassphraseView(ttk.Frame):
    """Passphrase generation screen with word count and separator controls."""

    def __init__(
        self,
        parent: tk.Widget,
        passphrase_generator: PassphraseGenerator,
        clipboard_service=None,
        settings=None,
        **kwargs,
    ) -> None:
        super().__init__(parent, style="TFrame", **kwargs)
        self._gen = passphrase_generator
        self._clipboard = clipboard_service
        self._settings = settings

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(padding=24)

        # Controls panel (left)
        controls = ttk.Frame(self, style="Card.TFrame")
        controls.pack(side="left", fill="y", padx=(0, 16))
        controls.configure(width=340)
        controls.pack_propagate(False)
        controls.configure(padding=20)

        ttk.Label(
            controls,
            text="Generate Passphrase",
            style="Heading.TLabel",
        ).pack(anchor="w", pady=(0, 16))

        # Word count
        ttk.Label(
            controls,
            text="Number of Words",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        self.word_count_var = tk.IntVar(value=4)
        count_frame = ttk.Frame(controls, style="Card.TFrame")
        count_frame.pack(fill="x", pady=(0, 16))

        for val, label in [(3, "3"), (4, "4"), (5, "5"), (6, "6")]:
            rb = ttk.Radiobutton(
                count_frame,
                text=label,
                variable=self.word_count_var,
                value=val,
            )
            rb.pack(side="left", padx=(0, 12))

        # Separator
        ttk.Label(
            controls,
            text="Separator",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(16, 8))

        self.separator_var = tk.StringVar(value="-")
        sep_combo = ttk.Combobox(
            controls,
            textvariable=self.separator_var,
            values=["-", " ", "_", ".", "", "+"],
            state="readonly",
            width=10,
        )
        sep_combo.pack(fill="x", pady=(0, 16))

        # Options
        self.capitalize_var = tk.BooleanVar(value=False)
        cb_cap = ttk.Checkbutton(
            controls,
            text="Capitalize first letter of each word",
            variable=self.capitalize_var,
        )
        cb_cap.pack(anchor="w", pady=3)

        self.numbers_var = tk.BooleanVar(value=False)
        cb_num = ttk.Checkbutton(
            controls,
            text="Add a random digit to each word",
            variable=self.numbers_var,
        )
        cb_num.pack(anchor="w", pady=3)

        # Generate button
        self.gen_btn = ttk.Button(
            controls,
            text="Generate Passphrase",
            style="TButton",
            command=self._generate,
        )
        self.gen_btn.pack(fill="x", pady=(20, 12))

        # Status banner
        self.status = StatusBanner(controls)
        self.status.pack(fill="x")

        # Output panel (right)
        output = ttk.Frame(self, style="Card.TFrame")
        output.pack(side="right", fill="both", expand=True)
        output.configure(padding=24)

        ttk.Label(
            output,
            text="Generated Passphrase",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 12))

        self.passphrase_var = tk.StringVar(value="")
        self.passphrase_entry = ttk.Entry(
            output,
            textvariable=self.passphrase_var,
            font=("Consolas", 12),
            state="readonly",
            justify="center",
        )
        self.passphrase_entry.pack(fill="x", pady=(0, 16))

        btn_frame = ttk.Frame(output, style="Card.TFrame")
        btn_frame.pack(fill="x")

        self.copy_btn = ttk.Button(
            btn_frame,
            text="Copy",
            style="Success.TButton",
            command=self._copy_passphrase,
            width=10,
        )
        self.copy_btn.pack(side="left", padx=(0, 8))

        self.clear_btn = ttk.Button(
            btn_frame,
            text="Clear",
            style="Danger.TButton",
            command=self._clear,
            width=10,
        )
        self.clear_btn.pack(side="left")

        # Info labels
        self.entropy_label = ttk.Label(
            output,
            text="",
            style="BodySmall.TLabel",
        )
        self.entropy_label.pack(anchor="w", pady=(16, 0))

        self.wordlist_label = ttk.Label(
            output,
            text=f"Wordlist size: {self._gen.wordlist_size:,} words",
            style="BodySmall.TLabel",
        )
        self.wordlist_label.pack(anchor="w")

    def _generate(self) -> None:
        """Generate a passphrase with current settings."""
        try:
            result = self._gen.generate(
                word_count=self.word_count_var.get(),
                separator=self.separator_var.get(),
                capitalize=self.capitalize_var.get(),
                add_numbers=self.numbers_var.get(),
            )

            self.passphrase_var.set(result.passphrase)
            self.entropy_label.configure(
                text=(
                    f"Estimated entropy: {result.entropy_bits:.1f} bits "
                    f"(theoretical search-space bound)"
                )
            )
            self.status.hide()

        except Exception:  # noqa: BLE001 - UI must not crash
            self.status.show("Passphrase generation failed.", level="error")

    def _copy_passphrase(self) -> None:
        """Copy passphrase to clipboard."""
        text = self.passphrase_var.get()
        if not text:
            return
        if self._clipboard:
            delay = 30
            if self._settings:
                delay = self._settings.clipboard_clear_seconds
            success = self._clipboard.copy_with_auto_clear(
                text, delay_seconds=delay
            )
            if success:
                self.status.show(
                    "Passphrase copied to clipboard. "
                    f"Will clear after {delay}s (best-effort).",
                    level="success",
                )
            else:
                self.status.show("Failed to copy to clipboard.", level="error")

    def _clear(self) -> None:
        """Clear the passphrase display."""
        self.passphrase_var.set("")
        self.entropy_label.configure(text="")
        if self._clipboard:
            self._clipboard.clear()
        self.status.hide()
