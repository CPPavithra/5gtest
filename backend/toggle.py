import requests
import os

# Example: Using Open5GS command line or API to simulate QoS profile change
def apply_qos_profile(enable=True):
    if enable:
        print("Applying High-Priority QoS Profile...")
        # Replace with your actual Open5GS config swap or DB update command
        # os.system("sudo open5gs-dbctl type qos-silver to qos-gold") 
        requests.post("http://localhost:8000/toggle-mode?mode=With_Open5GS_QoS")
    else:
        print("Removing QoS Constraints...")
        requests.post("http://localhost:8000/toggle-mode?mode=Without_Open5GS")

if __name__ == "__main__":
    import sys
    action = sys.argv[1] if len(sys.argv) > 1 else "on"
    apply_qos_profile(enable=(action == "on"))
