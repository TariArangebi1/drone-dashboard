import time
from pymavlink import mavutil

conn = mavutil.mavlink_connection("tcp:127.0.0.1:5762")
print("Waiting for drone...")
conn.wait_heartbeat()
print("Connected!")

# ask the drone to send its data 4 times a second
conn.mav.request_data_stream_send(
    conn.target_system, conn.target_component,
    mavutil.mavlink.MAV_DATA_STREAM_ALL, 4, 1
)

last_print = 0
altitude = lat = lon = speed = 0

while True:
    # 1. get a message
    msg = conn.recv_match(type=["GLOBAL_POSITION_INT", "VFR_HUD"], blocking=True)

    # 2. update whichever values it carries
    if msg.get_type() == "VFR_HUD":
        speed = msg.groundspeed
    else:
        altitude = msg.relative_alt
        lat = msg.lat
        lon = msg.lon

    # 3. print once a second
    now = time.time()
    time_since_last_print = now - last_print
    if time_since_last_print >= 1.00:
        print(altitude / 1000.0, lat / 1e7, lon / 1e7, speed)
        last_print = now