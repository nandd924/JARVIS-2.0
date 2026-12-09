"""Python startup hook for JARVIS presentation defaults."""

try:
    from core.female_presentation import apply
    apply()
except Exception:
    pass
