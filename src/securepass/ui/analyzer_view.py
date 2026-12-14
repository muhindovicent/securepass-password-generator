"""Password analyzer view for SecurePass."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from securepass.core.analyzer import PasswordAnalyzer
from securepass.ui.components import StatusBanner
from securepass.ui.theme import COLORS


class AnalyzerView(ttk.Frame):
    """Password strength analysis screen."""

    STRENGTH_COLORS = {
        "Very Weak": COLORS["error"],
        "Weak": COLORS["warning"],
        "Moderate": COLORS["warning"],
        "Strong": COLORS["success"],
        "Very Strong": COLORS["very_strong"],
    }

    def __init__(
        self,
        parent: tk.Widget,
        analyzer: PasswordAnalyzer,
        **kwargs,
    ) -> None:
        super().__init__(parent, style="TFrame", **kwargs)
        self._analyzer = analyzer

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(padding=24)

        # Input panel (left)
        input_panel = ttk.Frame(self, style="Card.TFrame")
        input_panel.pack(side="left", fill="y", padx=(0, 16))
        input_panel.configure(width=340)
        input_panel.pack_propagate(False)
        input_panel.configure(padding=20)

        ttk.Label(
            input_panel,
            text="Analyze Password",
            style="Heading.TLabel",
        ).pack(anchor="w", pady=(0, 16))

        ttk.Label(
            input_panel,
            text="Password to Analyze",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        self.password_var = tk.StringVar(value="")
        self.password_entry = ttk.Entry(
            input_panel,
            textvariable=self.password_var,
            font=("Consolas", 11),
            show="",
        )
        self.password_entry.pack(fill="x", pady=(0, 12))

        # Show/hide toggle
        self.show_var = tk.BooleanVar(value=False)
        cb_show = ttk.Checkbutton(
            input_panel,
            text="Show password",
            variable=self.show_var,
            command=self._toggle_show,
        )
        cb_show.pack(anchor="w", pady=(0, 16))

        self.analyze_btn = ttk.Button(
            input_panel,
            text="Analyze",
            style="TButton",
            command=self._analyze,
        )
        self.analyze_btn.pack(fill="x", pady=(0, 12))

        self.clear_btn = ttk.Button(
            input_panel,
            text="Clear Input",
            style="Danger.TButton",
            command=self._clear,
        )
        self.clear_btn.pack(fill="x")

        self.status = StatusBanner(input_panel)
        self.status.pack(fill="x", pady=(16, 0))

        # Results panel (right)
        results = ttk.Frame(self, style="Card.TFrame")
        results.pack(side="right", fill="both", expand=True)
        results.configure(padding=24)

        ttk.Label(
            results,
            text="Analysis Results",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 16))

        # Strength classification (large)
        self.strength_var = tk.StringVar(value="Not analyzed")
        self.strength_label = ttk.Label(
            results,
            textvariable=self.strength_var,
            style="Accent.TLabel",
            font=("Segoe UI", 20, "bold"),
        )
        self.strength_label.pack(anchor="w", pady=(0, 24))

        # Metrics grid
        metrics_frame = ttk.Frame(results, style="Card.TFrame")
        metrics_frame.pack(fill="x", pady=(0, 24))

        self._metric_row(metrics_frame, "Length", "0 chars", 0)
        self._metric_row(metrics_frame, "Entropy", "0 bits", 1)
        self._metric_row(metrics_frame, "Categories", "0 of 4", 2)

        # Character composition
        comp_frame = ttk.Labelframe(results, text="Character Composition", padding=12)
        comp_frame.pack(fill="x", pady=(0, 24))

        self.comp_labels = {}
        for label_text in ["Uppercase", "Lowercase", "Digits", "Symbols"]:
            row = ttk.Frame(comp_frame, style="Card.TFrame")
            row.pack(fill="x", pady=2)
            ttk.Label(
                row,
                text=label_text + ":",
                style="Body.TLabel",
                width=14,
            ).pack(side="left")
            var = tk.StringVar(value="No")
            lbl = ttk.Label(row, textvariable=var, style="Body.TLabel")
            lbl.pack(side="left")
            self.comp_labels[label_text.lower()] = var

        # Weaknesses
        weak_frame = ttk.Labelframe(results, text="Weakness Observations", padding=12)
        weak_frame.pack(fill="x", pady=(0, 24))

        self.weakness_text = tk.Text(
            weak_frame,
            height=6,
            wrap="word",
            font=("Segoe UI", 10),
            background=COLORS["surface_light"],
            foreground=COLORS["text"],
            borderwidth=0,
            highlightthickness=0,
        )
        self.weakness_text.pack(fill="x")

        # Assumptions disclaimer
        self.assumptions_var = tk.StringVar(value="")
        ttk.Label(
            results,
            textvariable=self.assumptions_var,
            style="BodySmall.TLabel",
            wraplength=600,
            justify="left",
        ).pack(anchor="w", pady=(16, 0))

    def _metric_row(self, parent, label, value, column) -> None:
        frame = ttk.Frame(parent, style="Card.TFrame")
        frame.grid(row=0, column=column, padx=12, sticky="ew")
        parent.columnconfigure(column, weight=1)

        ttk.Label(
            frame,
            text=label,
            style="BodySmall.TLabel",
        ).pack(anchor="center")
        var = tk.StringVar(value=value)
        ttk.Label(
            frame,
            textvariable=var,
            style="Accent.TLabel",
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="center")
        setattr(self, f"metric_{column}", var)

    def _toggle_show(self) -> None:
        """Toggle password visibility between masked and readable."""
        self.password_entry.configure(
            show="" if self.show_var.get() else "*"
        )

    def _analyze(self) -> None:
        """Analyze the entered password."""
        password = self.password_var.get()
        if not password:
            self.status.show("Please enter a password to analyze.", level="warning")
            return

        try:
            result = self._analyzer.analyze(password)

            # Update metrics
            self.metric_0.set(f"{result.length} chars")
            self.metric_1.set(
                f"{result.entropy_bits:.1f} bits "
                f"(search-space upper bound)"
            )
            self.metric_2.set(f"{result.category_count} of 4")

            # Strength
            self.strength_var.set(result.strength)
            color = self.STRENGTH_COLORS.get(result.strength, COLORS["accent"])
            self.strength_label.configure(foreground=color)

            # Composition
            self.comp_labels["uppercase"].set("Yes" if result.has_uppercase else "No")
            self.comp_labels["lowercase"].set("Yes" if result.has_lowercase else "No")
            self.comp_labels["digits"].set("Yes" if result.has_digits else "No")
            self.comp_labels["symbols"].set("Yes" if result.has_symbols else "No")

            # Weaknesses
            self.weakness_text.delete("1.0", "end")
            if result.weaknesses:
                self.weakness_text.insert(
                    "1.0", "\n".join(f"\u2022 {w}" for w in result.weaknesses)
                )
            else:
                self.weakness_text.insert("1.0", "No significant weaknesses detected.")

            # Assumptions
            self.assumptions_var.set(
                "Note: " + result.assumptions
                if result.assumptions
                else (
                    "Entropy is a theoretical search-space estimate, not a "
                    "guarantee of actual security."
                )
            )

            self.status.hide()

        except Exception:  # noqa: BLE001 - UI must not crash
            self.status.show("Analysis failed.", level="error")

    def _clear(self) -> None:
        """Clear the input and results."""
        self.password_var.set("")
        self.strength_var.set("Not analyzed")
        self.strength_label.configure(foreground=COLORS["accent"])
        self.metric_0.set("0 chars")
        self.metric_1.set("0 bits")
        self.metric_2.set("0 of 4")
        for var in self.comp_labels.values():
            var.set("No")
        self.weakness_text.delete("1.0", "end")
        self.assumptions_var.set("")
        self.status.hide()
