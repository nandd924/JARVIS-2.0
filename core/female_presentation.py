"""Female presentation defaults for JARVIS.

This module is intentionally additive: it keeps the existing assistant pipeline
and only changes presentation defaults and rendering.
"""

from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainterPath, QPen, QRadialGradient


FEMALE_VOICES = ("Aoede", "Kore")
DEFAULT_FEMALE_VOICE = "Aoede"


def apply_voice_defaults() -> None:
    """Make the Live voice female by default while preserving stored config."""
    try:
        import memory.config_manager as config

        config.AVAILABLE_VOICES = list(FEMALE_VOICES)
        config.DEFAULT_VOICE = DEFAULT_FEMALE_VOICE

        original_get_voice = getattr(config, "get_voice", None)

        def get_voice() -> str:
            try:
                value = str(config.load_api_keys().get("voice_name", "") or "").strip()
            except Exception:
                value = ""
            if value in FEMALE_VOICES:
                return value
            # Older installs may contain a neutral/male default. Upgrade it.
            return DEFAULT_FEMALE_VOICE

        def save_voice(voice_name: str) -> None:
            config.ensure_config_dir()
            data = {}
            if config.CONFIG_FILE.exists():
                try:
                    data = config.json.loads(config.CONFIG_FILE.read_text(encoding="utf-8"))
                except Exception:
                    data = {}
            value = str(voice_name or "").strip()
            data["voice_name"] = value if value in FEMALE_VOICES else DEFAULT_FEMALE_VOICE
            config.CONFIG_FILE.write_text(config.json.dumps(data, indent=4), encoding="utf-8")

        config.get_voice = get_voice
        config.save_voice = save_voice

        # Keep an old config compatible without rewriting it until the user changes it.
        if original_get_voice is not None:
            pass
    except Exception:
        pass


def install_female_avatar() -> None:
    """Add a feminine holographic silhouette around the existing measured head."""
    try:
        from core.avatar import HoloAvatar

        if getattr(HoloAvatar, "_jarvis_female_presentation", False):
            return

        original_paint = HoloAvatar.paint

        def _paint_female(p, self, cx, cy, r, primary, accent, bg=None):
            if bg is None:
                bg = QColor(0, 0, 0)

            # Soft shoulder/bust silhouette behind the head.
            shoulder_y = cy + r * 1.02
            glow = QRadialGradient(cx, shoulder_y, r * 1.55)
            glow.setColorAt(0.0, QColor(primary.red(), primary.green(), primary.blue(), 46))
            glow.setColorAt(0.72, QColor(primary.red(), primary.green(), primary.blue(), 18))
            glow.setColorAt(1.0, QColor(primary.red(), primary.green(), primary.blue(), 0))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(glow)
            p.drawEllipse(QRectF(cx - r * 1.55, cy - r * 0.50,
                                 r * 3.10, r * 2.72))

            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor(primary.red(), primary.green(), primary.blue(), 170), max(1.0, r * 0.012)))

            bust = QPainterPath()
            bust.moveTo(cx - r * 0.72, shoulder_y + r * 0.58)
            bust.cubicTo(cx - r * 0.62, shoulder_y - r * 0.02,
                         cx - r * 0.32, shoulder_y - r * 0.20,
                         cx, shoulder_y - r * 0.18)
            bust.cubicTo(cx + r * 0.32, shoulder_y - r * 0.20,
                         cx + r * 0.62, shoulder_y - r * 0.02,
                         cx + r * 0.72, shoulder_y + r * 0.58)
            p.drawPath(bust)

            # Symmetrical holographic shoulder armor accents.
            p.setPen(QPen(QColor(accent.red(), accent.green(), accent.blue(), 150), max(1.0, r * 0.008)))
            p.drawArc(QRectF(cx - r * 1.05, shoulder_y - r * 0.15,
                             r * 2.10, r * 1.05), 205 * 16, 130 * 16)

            # Long, slightly asymmetric holographic hair frame behind the face.
            p.setPen(QPen(QColor(primary.red(), primary.green(), primary.blue(), 125), max(1.0, r * 0.018)))
            for side in (-1.0, 1.0):
                hair = QPainterPath()
                sx = cx + side * r * 0.58
                hair.moveTo(sx, cy - r * 0.48)
                hair.cubicTo(cx + side * r * 0.86, cy - r * 0.05,
                             cx + side * r * 0.78, cy + r * 0.78,
                             cx + side * r * 0.48, cy + r * 1.08)
                p.drawPath(hair)

            # Small centered holographic chest mark.
            p.setPen(QPen(QColor(primary.red(), primary.green(), primary.blue(), 210), max(1.0, r * 0.010)))
            p.drawEllipse(QPointF(cx, shoulder_y + r * 0.16), r * 0.055, r * 0.055)

            original_paint(p, self, cx, cy, r, primary, accent, bg)

        def paint(self, p, cx, cy, r, primary, accent, bg=None):
            _paint_female(p, self, cx, cy, r, primary, accent, bg)

        HoloAvatar.paint = paint
        HoloAvatar._jarvis_female_presentation = True

    except Exception:
        pass


def apply() -> None:
    apply_voice_defaults()
    install_female_avatar()
