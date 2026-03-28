def update_throughput(twin, value):
    for ue in twin.ues.values():
        ue["throughput"] = value
