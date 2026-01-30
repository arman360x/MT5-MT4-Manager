"""System tray functionality for MT Launcher"""

import threading
from typing import Callable, Optional

try:
    import pystray
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False


class SystemTray:
    """System tray icon and menu"""

    def __init__(
            self,
            on_show: Optional[Callable] = None,
            on_quit: Optional[Callable] = None,
            on_launch_all: Optional[Callable] = None,
            on_stop_all: Optional[Callable] = None
    ):
        self._on_show = on_show
        self._on_quit = on_quit
        self._on_launch_all = on_launch_all
        self._on_stop_all = on_stop_all
        self._icon = None
        self._thread = None

    def _create_icon_image(self, size: int = 64) -> 'Image':
        """Create a simple icon image"""
        # Create a trading-themed icon
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        # Background circle
        draw.ellipse([2, 2, size-2, size-2], fill='#1a1a2e', outline='#0078d4', width=2)

        # Simple candlestick chart representation
        # Green candle (bullish)
        draw.rectangle([15, 25, 22, 45], fill='#00d26a')
        draw.line([(18, 20), (18, 25)], fill='#00d26a', width=2)
        draw.line([(18, 45), (18, 50)], fill='#00d26a', width=2)

        # Red candle (bearish)
        draw.rectangle([28, 30, 35, 50], fill='#ff4757')
        draw.line([(31, 25), (31, 30)], fill='#ff4757', width=2)
        draw.line([(31, 50), (31, 55)], fill='#ff4757', width=2)

        # Another green candle
        draw.rectangle([41, 20, 48, 40], fill='#00d26a')
        draw.line([(44, 15), (44, 20)], fill='#00d26a', width=2)
        draw.line([(44, 40), (44, 48)], fill='#00d26a', width=2)

        return image

    def _create_menu(self):
        """Create the tray menu"""
        return pystray.Menu(
            pystray.MenuItem("Show", self._handle_show, default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Launch All", self._handle_launch_all),
            pystray.MenuItem("Stop All", self._handle_stop_all),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", self._handle_quit)
        )

    def _handle_show(self, icon, item):
        """Handle show menu item"""
        if self._on_show:
            self._on_show()

    def _handle_quit(self, icon, item):
        """Handle quit menu item"""
        self.stop()
        if self._on_quit:
            self._on_quit()

    def _handle_launch_all(self, icon, item):
        """Handle launch all menu item"""
        if self._on_launch_all:
            self._on_launch_all()

    def _handle_stop_all(self, icon, item):
        """Handle stop all menu item"""
        if self._on_stop_all:
            self._on_stop_all()

    def start(self):
        """Start the system tray icon"""
        if not TRAY_AVAILABLE:
            return False

        image = self._create_icon_image()
        menu = self._create_menu()

        self._icon = pystray.Icon(
            name="MT Launcher",
            icon=image,
            title="MT4/MT5 Account Launcher",
            menu=menu
        )

        self._thread = threading.Thread(target=self._icon.run, daemon=True)
        self._thread.start()

        return True

    def stop(self):
        """Stop the system tray icon"""
        if self._icon:
            self._icon.stop()
            self._icon = None

    def update_tooltip(self, text: str):
        """Update the tray icon tooltip"""
        if self._icon:
            self._icon.title = text

    @staticmethod
    def is_available() -> bool:
        """Check if system tray is available"""
        return TRAY_AVAILABLE


def create_app_icon(output_path: str, size: int = 64):
    """Create and save an application icon"""
    if not TRAY_AVAILABLE:
        print("PIL not available, cannot create icon")
        return False

    try:
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        # Background
        draw.ellipse([2, 2, size-2, size-2], fill='#1a1a2e', outline='#0078d4', width=3)

        # Candlesticks (scaled for size)
        scale = size / 64

        # Green candle
        x1, y1, x2, y2 = int(15*scale), int(25*scale), int(22*scale), int(45*scale)
        cx = (x1 + x2) // 2
        draw.rectangle([x1, y1, x2, y2], fill='#00d26a')
        draw.line([(cx, int(20*scale)), (cx, y1)], fill='#00d26a', width=max(1, int(2*scale)))
        draw.line([(cx, y2), (cx, int(50*scale))], fill='#00d26a', width=max(1, int(2*scale)))

        # Red candle
        x1, y1, x2, y2 = int(28*scale), int(30*scale), int(35*scale), int(50*scale)
        cx = (x1 + x2) // 2
        draw.rectangle([x1, y1, x2, y2], fill='#ff4757')
        draw.line([(cx, int(25*scale)), (cx, y1)], fill='#ff4757', width=max(1, int(2*scale)))
        draw.line([(cx, y2), (cx, int(55*scale))], fill='#ff4757', width=max(1, int(2*scale)))

        # Another green candle
        x1, y1, x2, y2 = int(41*scale), int(20*scale), int(48*scale), int(40*scale)
        cx = (x1 + x2) // 2
        draw.rectangle([x1, y1, x2, y2], fill='#00d26a')
        draw.line([(cx, int(15*scale)), (cx, y1)], fill='#00d26a', width=max(1, int(2*scale)))
        draw.line([(cx, y2), (cx, int(48*scale))], fill='#00d26a', width=max(1, int(2*scale)))

        # Save as ICO
        if output_path.endswith('.ico'):
            # Create multiple sizes for ICO
            sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
            images = []
            for s in sizes:
                resized = image.resize(s, Image.Resampling.LANCZOS)
                images.append(resized)
            images[0].save(output_path, format='ICO', sizes=[(i.width, i.height) for i in images])
        else:
            image.save(output_path)

        return True

    except Exception as e:
        print(f"Error creating icon: {e}")
        return False


def create_header_logo(output_path: str, width: int = 200, height: int = 60):
    """Create a header logo image"""
    if not TRAY_AVAILABLE:
        print("PIL not available, cannot create logo")
        return False

    try:
        image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        # Icon on the left
        icon_size = height - 10
        icon_x = 5
        icon_y = 5

        # Background circle for icon
        draw.ellipse(
            [icon_x, icon_y, icon_x + icon_size, icon_y + icon_size],
            fill='#1a1a2e',
            outline='#0078d4',
            width=2
        )

        # Candlesticks in icon
        scale = icon_size / 64
        offset_x = icon_x
        offset_y = icon_y

        # Green candle
        x1 = offset_x + int(15*scale)
        y1 = offset_y + int(25*scale)
        x2 = offset_x + int(22*scale)
        y2 = offset_y + int(45*scale)
        cx = (x1 + x2) // 2
        draw.rectangle([x1, y1, x2, y2], fill='#00d26a')

        # Red candle
        x1 = offset_x + int(28*scale)
        y1 = offset_y + int(30*scale)
        x2 = offset_x + int(35*scale)
        y2 = offset_y + int(50*scale)
        draw.rectangle([x1, y1, x2, y2], fill='#ff4757')

        # Another green candle
        x1 = offset_x + int(41*scale)
        y1 = offset_y + int(20*scale)
        x2 = offset_x + int(48*scale)
        y2 = offset_y + int(40*scale)
        draw.rectangle([x1, y1, x2, y2], fill='#00d26a')

        image.save(output_path)
        return True

    except Exception as e:
        print(f"Error creating logo: {e}")
        return False
