from __future__ import annotations

from fieldcore.protocol.base import BaseProtocol


class WeatherSensorProtocol(BaseProtocol):
    """
    RS485 protocol for weather sensors.

    TODO: replace encode_request and decode_response with the actual
    frame format once the sensor spec is available.
    Currently sends a minimal placeholder frame and returns raw hex.
    """

    def encode_request(self, command: str, **kwargs) -> bytes:
        address: int = kwargs.get("address", 1)
        # TODO: build real frame — e.g. [STX, addr, cmd, ETX, crc]
        return bytes([0x02, address & 0xFF, 0x01, 0x03])

    def decode_response(self, data: bytes) -> dict:
        if not data:
            raise ValueError("Empty response from sensor")

        # TODO: parse actual response frame into named fields:
        # return {
        #     "temperature": ...,
        #     "humidity": ...,
        #     "wind_speed": ...,
        #     "wind_dir": ...,
        #     "pressure": ...,
        # }
        return {"raw": data.hex()}
