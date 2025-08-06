
import urequests
import json
import config

API_BASE_URL = "https://api.tailscale.com/api/v2"

def get_device_id(api_key, device_name):
    headers = {
        "Authorization": f"Bearer {api_key}"
    }
    try:
        response = urequests.get(f"{API_BASE_URL}/tailnet/{config.TAILSCALE_TAILNET}/devices", headers=headers)
        if response.status_code == 200:
            devices = response.json().get("devices", [])
            for device in devices:
                if device.get("name") == device_name:
                    return device.get("id")
            print(f"Device with name '{device_name}' not found.")
            return None
        else:
            print(f"Error getting devices: {response.status_code} {response.text}")
            return None
    except Exception as e:
        print(f"Error in get_device_id: {e}")
        return None

def set_funnel(api_key, device_id, allow=True):
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "allow": allow,
        "httpsig": True,
        "funnel": {
            "port": config.WEB_SERVER_PORT
        }
    }
    try:
        response = urequests.patch(f"{API_BASE_URL}/device/{device_id}/features/funnel", headers=headers, data=json.dumps(data))
        if response.status_code == 200:
            print("Funnel settings updated successfully.")
            return True
        else:
            print(f"Error setting funnel: {response.status_code} {response.text}")
            return False
    except Exception as e:
        print(f"Error in set_funnel: {e}")
        return False

def get_funnel_url(api_key, device_name):
    device_id = get_device_id(api_key, device_name)
    if device_id and set_funnel(api_key, device_id):
        # After enabling the funnel, the device object needs to be fetched again to get the public URL
        headers = {
            "Authorization": f"Bearer {api_key}"
        }
        try:
            response = urequests.get(f"{API_BASE_URL}/tailnet/{config.TAILSCALE_TAILNET}/devices", headers=headers)
            if response.status_code == 200:
                devices = response.json().get("devices", [])
                for device in devices:
                    if device.get("id") == device_id:
                        dns_name = device.get("dnsName")
                        if dns_name:
                            # The funnel URL is the device's DNS name
                            return f"https://{dns_name}"
                return None
            else:
                return None
        except Exception as e:
            print(f"Error in get_funnel_url: {e}")
            return None
    return None
