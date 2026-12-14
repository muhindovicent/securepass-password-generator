"""Password generator view for SecurePass."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from securepass.core.analyzer import PasswordAnalyzer
from securepass.core.generator import PasswordGenerator
from securepass.core.policies import PasswordPolicy
from securepass.core.validators import ValidationError
from securepass.ui.components import (
    CategoryCheckboxes,
    ExcludedCharsInput,
    LengthSlider,
    PasswordDisplay,
    StatusBanner,
)


class GeneratorView(ttk.Frame):
    """Password generation screen with policy controls and strength display."""

    def __init__(
        self,
        parent: tk.Widget,
        generator: PasswordGenerator,
        analyzer: PasswordAnalyzer,
        clipboard_service=None,
        settings=None,
        **kwargs,
    ) -> None:
        super().__init__(parent, style="TFrame", **kwargs)
        self._generator = generator
        self._analyzer = analyzer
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
            text="Generate Password",
            style="Heading.TLabel",
        ).pack(anchor="w", pady=(0, 16))

        # Length
        self.length_slider = LengthSlider(
            controls,
            min_value=self._generator.policy.min_length,
            max_value=self._generator.policy.max_length,
            default=self._generator.policy.min_length,
            on_change=self._on_length_change,
        )
        self.length_slider.pack(fill="x", pady=(0, 16))

        # Categories
        self.categories = CategoryCheckboxes(controls)
        self.categories.pack(fill="x", pady=(0, 16))

        # Excluded chars
        self.excluded = ExcludedCharsInput(controls)
        self.excluded.pack(fill="x", pady=(0, 16))

        # Generate button
        self.gen_btn = ttk.Button(
            controls,
            text="Generate Password",
            style="TButton",
            command=self._generate,
        )
        self.gen_btn.pack(fill="x", pady=(0, 12))

        # Status banner
        self.status = StatusBanner(controls)
        self.status.pack(fill="x")

        # Output panel (right)
        output = ttk.Frame(self, style="Card.TFrame")
        output.pack(side="right", fill="both", expand=True)
        output.configure(padding=24)

        ttk.Label(
            output,
            text="Generated Password",
            style="Subheading.TLabel",
        ).pack(anchor="w", pady=(0, 12))

        self.display = PasswordDisplay(
            output,
            on_copy=self._copy_password,
            on_clear=self._clear_password,
        )
        self.display.pack(fill="both", expand=True)

    def _on_length_change(self, value: int) -> None:
        """Update generator policy min_length when slider changes."""
        try:
            policy = PasswordPolicy(
                min_length=value,
                max_length=max(value, self._generator.policy.max_length),
                require_uppercase=self._generator.policy.require_uppercase,
                require_lowercase=self._generator.policy.require_lowercase,
                require_digits=self._generator.policy.require_digits,
                require_symbols=self._generator.policy.require_symbols,
                min_categories=self._generator.policy.min_categories,
                excluded_characters=self._generator.policy.excluded_characters,
                exclude_ambiguous=self._generator.policy.exclude_ambiguous,
            )
            self._generator.policy = policy
        except ValidationError:
            pass

    def _generate(self) -> None:
        """Generate a password with current settings."""
        try:
            # Build policy from UI
            cats = self.categories.get_values()
            excluded = self.excluded.get_value()
            length = self.length_slider.get_value()

            policy = PasswordPolicy(
                min_length=length,
                max_length=max(length, 64),
                require_uppercase=cats["require_uppercase"],
                require_lowercase=cats["require_lowercase"],
                require_digits=cats["require_digits"],
                require_symbols=cats["require_symbols"],
                min_categories=sum(
                    [cats["require_uppercase"], cats["require_lowercase"],
                     cats["require_digits"], cats["require_symbols"]]
                ),
                excluded_characters=excluded,
                exclude_ambiguous=cats["exclude_ambiguous"],
            )
            self._generator.policy = policy

            result = self._generator.generate(length=length)

            # Display password
            self.display.set_password(result.password)
            self.display.set_strength(
                result.password and self._analyzer.analyze(result.password).strength,
                "accent",
            )
            self.display.set_entropy(
                f"Theoretical search-space upper bound: "
                f"{result.entropy_bits:.1f} bits "
                f"(not a guarantee of actual password strength)"
            )

            self.status.hide()

        except ValidationError as exc:
            self.status.show(str(exc), level="error")
        except Exception:  # noqa: BLE001 - UI must not crash
            self.status.show("Generation failed. Please check your settings.", level="error")

    def _copy_password(self, password: str) -> None:
        """Copy password to clipboard."""
        if self._clipboard:
            delay = 30
            if self._settings:
                delay = self._settings.clipboard_clear_seconds
            success = self._clipboard.copy_with_auto_clear(
                password, delay_seconds=delay
            )
            if success:
                self.status.show(
                    "Password copied to clipboard. "
                    f"Will clear after {delay}s (best-effort).",
                    level="success",
                )
            else:
                self.status.show("Failed to copy to clipboard.", level="error")
        else:
            self.status.show("Clipboard service unavailable.", level="error")

    def _clear_password(self) -> None:
        """Clear the displayed password."""
        self.display.clear()
        if self._clipboard:
            self._clipboard.clear()
        self.status.hide()
