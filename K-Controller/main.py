#!/usr/bin/env python3
"""K-Controller - Generic gamepad mapper for Linux."""

from app.application import Application


if __name__ == "__main__":
    application = Application()
    raise SystemExit(application.run())
