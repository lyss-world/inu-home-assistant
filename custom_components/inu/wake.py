"""Local Wake-on-LAN for one explicitly configured LAN adapter."""
from ipaddress import IPv4Address, IPv4Network
import re
import socket

from .const import DEFAULT_WAKE_BROADCAST

_PRIVATE_LANS = tuple(map(IPv4Network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "169.254.0.0/16")))


def normalize_mac(value: str) -> str:
    value = value.strip()
    compact = re.fullmatch(r"[0-9a-fA-F]{12}", value)
    separated = re.fullmatch(r"[0-9a-fA-F]{2}(?P<sep>[:-])(?:[0-9a-fA-F]{2}(?P=sep)){4}[0-9a-fA-F]{2}", value)
    if not (compact or separated):
        raise ValueError("Invalid MAC address")
    digits = value.replace(":", "").replace("-", "").upper()
    if digits == "0" * 12 or int(digits[:2], 16) & 1:
        raise ValueError("Expected an individual adapter MAC address")
    return ":".join(digits[i:i + 2] for i in range(0, 12, 2))


def normalize_broadcast(value: str) -> str:
    """Accept an explicit local IPv4 destination without DNS resolution."""
    address = IPv4Address(value.strip() or DEFAULT_WAKE_BROADCAST)
    if str(address) != DEFAULT_WAKE_BROADCAST and not any(address in lan for lan in _PRIVATE_LANS):
        raise ValueError("Expected a local IPv4 address")
    return str(address)


def send_wake_packet(mac: str, broadcast: str = DEFAULT_WAKE_BROADCAST) -> None:
    destination = normalize_broadcast(broadcast)
    address = bytes.fromhex(normalize_mac(mac).replace(":", ""))
    packet = b"\xff" * 6 + address * 16
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
        sender.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sender.settimeout(2)
        sender.sendto(packet, (destination, 9))
