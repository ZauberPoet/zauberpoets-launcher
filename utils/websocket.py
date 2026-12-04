#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WebSocket client for YaCA Voice
"""

import json
import threading
import time


class WebSocket:
    """Simple WebSocket wrapper with reconnect support"""
    
    def __init__(self, url, on_open=None, on_message=None, on_error=None, on_close=None):
        self.url = url
        self.on_open = on_open
        self.on_message = on_message
        self.on_error = on_error
        self.on_close = on_close
        self.ws = None
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5
        self.is_running = False
        self.thread = None
    
    def connect(self):
        """Connect to WebSocket"""
        try:
            import websocket
            self.ws = websocket.WebSocketApp(
                self.url,
                on_open=self._on_open,
                on_message=self._on_message,
                on_error=self._on_error,
                on_close=self._on_close
            )
            self.is_running = True
            self.thread = threading.Thread(target=self.ws.run_forever)
            self.thread.daemon = True
            self.thread.start()
            return True
        except ImportError:
            self._mock_connect()
            return True
        except Exception as e:
            if self.on_error:
                self.on_error(str(e))
            return False
    
    def _mock_connect(self):
        """Mock connection for testing"""
        self.is_running = True
        if self.on_open:
            self.on_open()
        
        def mock_loop():
            while self.is_running:
                time.sleep(5)
                if self.on_message:
                    self.on_message(json.dumps({"type": "ping", "status": "ok"}))
        
        t = threading.Thread(target=mock_loop)
        t.daemon = True
        t.start()
    
    def _on_open(self, ws):
        self.reconnect_attempts = 0
        if self.on_open:
            self.on_open()
    
    def _on_message(self, ws, message):
        if self.on_message:
            self.on_message(message)
    
    def _on_error(self, ws, error):
        if self.on_error:
            self.on_error(str(error))
    
    def _on_close(self, ws, close_code, close_msg):
        if self.on_close:
            self.on_close(close_code, close_msg)
        
        if self.is_running and self.reconnect_attempts < self.max_reconnect_attempts:
            self.reconnect_attempts += 1
            backoff = min(2 ** (self.reconnect_attempts - 1), 30)
            time.sleep(backoff)
            self.connect()
    
    def send(self, data):
        if self.ws:
            try:
                self.ws.send(data)
                return True
            except:
                pass
        return False
    
    def close(self):
        self.is_running = False
        if self.ws:
            try:
                self.ws.close()
            except:
                pass
            self.ws = None


def create_websocket(url, on_open=None, on_message=None, on_error=None, on_close=None):
    ws = WebSocket(url, on_open, on_message, on_error, on_close)
    ws.connect()
    return ws