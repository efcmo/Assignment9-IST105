import requests
from requests.auth import HTTPBasicAuth
from dnac_config import DNAC
import urllib3

# Disable SSL warnings for sandbox
urllib3.disable_warnings()


class DNACManager:
    def __init__(self):
        self.token = None

    def get_auth_token(self):
        """Authenticates to DNA Center and stores token"""
        url = f"https://{DNAC['host']}:{DNAC['port']}/dna/system/api/v1/auth/token"
        response = requests.post(
            url,
            auth=HTTPBasicAuth(DNAC["username"], DNAC["password"]),
            verify=False,
            timeout=10,
        )
        response.raise_for_status()
        self.token = response.json().get("Token")
        return self.token

    def _headers(self):
        """Return headers with token, auto-auth if needed."""
        if not self.token:
            self.get_auth_token()
        return {"X-Auth-Token": self.token}

    def get_network_devices(self):
        """Retrieve all network devices."""
        url = f"https://{DNAC['host']}:{DNAC['port']}/api/v1/network-device"
        response = requests.get(
            url,
            headers=self._headers(),
            verify=False,
            timeout=10,
        )
        response.raise_for_status()
        return response.json().get("response", [])

    def get_device_interfaces(self, device_ip):
        """
        Find a device by management IP and return its interfaces.
        This mirrors the logic from 10_dnac_network.py.
        """
        devices = self.get_network_devices()
        device = next(
            (d for d in devices if d.get("managementIpAddress") == device_ip), None
        )
        if not device:
            return []

        url = f"https://{DNAC['host']}:{DNAC['port']}/api/v1/interface"
        params = {"deviceId": device["id"]}
        response = requests.get(
            url,
            headers=self._headers(),
            params=params,
            verify=False,
            timeout=10,
        )
        response.raise_for_status()
        return response.json().get("response", [])
