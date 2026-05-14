import gi
gi.require_version('Gst', '1.0')
gi.require_version('GstVideo', '1.0')
from gi.repository import Gst, GObject, GstVideo
import structlog
import os

logger = structlog.get_logger(__name__)

class GStreamerPlayer:
    def __init__(self):
        Gst.init(None)
        self.pipeline = None
        self.bus = None
        self._is_playing = False

    def build_pipeline(self, rtsp_url: str, xid: int = None, error_callback=None):
        """
        Build a GStreamer pipeline for RTSP.
        If xid is provided, it will render to that window ID (PyQt integration).
        """
        # Optimized pipeline using decodebin for automatic codec selection
        pipeline_str = (
            f"rtspsrc location={rtsp_url} latency=0 buffer-mode=none drop-on-latency=true "
            "! rtph264depay ! h264parse ! decodebin ! videoconvert ! ximagesink"
        )
        
        logger.info("building_pipeline", pipeline=pipeline_str)
        self.pipeline = Gst.parse_launch(pipeline_str)
        
        self.bus = self.pipeline.get_bus()
        self.bus.add_signal_watch()
        
        if xid:
            self.bus.enable_sync_message_emission()
            self.bus.connect("sync-message::element", self._on_sync_message, xid)
            
        if error_callback:
            self.bus.connect("message::error", self._on_error, error_callback)
            self.bus.connect("message::state-changed", self._on_state_changed, error_callback)

    def _on_error(self, bus, message, callback):
        err, debug = message.parse_error()
        logger.error("gst_error", error=err.message, debug=debug)
        if callback:
            callback(f"GStreamer Error: {err.message}")

    def _on_state_changed(self, bus, message, callback):
        old, new, pending = message.parse_state_changed()
        if message.src == self.pipeline:
            msg = f"Pipeline state changed: {old.value_name} -> {new.value_name}"
            logger.debug("pipeline_state_changed", msg=msg)
            if callback:
                callback(msg)

    def _on_sync_message(self, bus, message, window_id):
        if message.get_structure().get_name() == 'prepare-window-handle':
            imagesink = message.src
            # imagesink.set_property("force-aspect-ratio", True)
            imagesink.set_window_handle(window_id)

    def play(self):
        if self.pipeline:
            self.pipeline.set_state(Gst.State.PLAYING)
            self._is_playing = True
            logger.info("pipeline_playing")

    def stop(self):
        if self.pipeline:
            self.pipeline.set_state(Gst.State.NULL)
            self._is_playing = False
            logger.info("pipeline_stopped")

    def is_playing(self):
        return self._is_playing
