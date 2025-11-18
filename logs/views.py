from django.shortcuts import render
from django.http import HttpResponse
from django.conf import settings
from pymongo import MongoClient
import datetime

from dnac_api import DNACManager


def get_mongo_collection(name):
    client = MongoClient(settings.MONGO_URI)
    db = client[settings.MONGO_DB_NAME]
    return db[name]


def index(request):
    """Home dashboard showing logs."""
    logs = get_mongo_collection("events").find().sort("_id", -1)
    return render(request, "logs.html", {"logs": logs})


def add_log(request):
    """Test log insertion."""
    collection = get_mongo_collection("events")
    collection.insert_one({
        "message": "Test log added",
        "timestamp": datetime.datetime.utcnow()
    })
    return HttpResponse("Test log added!")


def get_token(request):
    """Get DNA Center token and log event."""
    dnac = DNACManager()
    token = dnac.get_auth_token()

    get_mongo_collection("events").insert_one({
        "message": f"Retrieved Token: {token}",
        "timestamp": datetime.datetime.utcnow()
    })

    return HttpResponse(f"Token Retrieved: {token}")


def list_devices(request):
    """Get DNA Center device list and display."""
    dnac = DNACManager()
    devices = dnac.get_network_devices()

    # log to MongoDB
    get_mongo_collection("events").insert_one({
        "message": f"Retrieved {len(devices)} devices",
        "timestamp": datetime.datetime.utcnow()
    })

    return render(request, "devices.html", {"devices": devices})


def device_interfaces(request, ip):
    """Get interfaces for a device by management IP."""
    dnac = DNACManager()
    interfaces = dnac.get_device_interfaces(ip)

    # log event
    get_mongo_collection("events").insert_one({
        "message": f"Retrieved {len(interfaces)} interfaces for {ip}",
        "timestamp": datetime.datetime.utcnow()
    })

    return render(request, "interfaces.html", {
        "interfaces": interfaces,
        "device_ip": ip
    })

