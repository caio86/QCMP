import time
import sys

log_file = "./data/h3_rx_stats.csv"

with open(log_file, "w") as f:
    f.write("timestamp,rx_packets,rx_bytes\n")

while True:
    try:
        with open("/sys/class/net/eth0/statistics/rx_packets", "r") as f:
            rx_packets = f.read().strip()

        with open("/sys/class/net/eth0/statistics/rx_bytes", "r") as f:
            rx_bytes = f.read().strip()

        print(f"{rx_packets=},{rx_bytes=}")

        with open(log_file, "a") as f:
            f.write(f"{int(time.time())},{rx_packets},{rx_bytes}\n")

    except KeyboardInterrupt:
        print("Exiting")
    except Exception as e:
        print("Error: ", e, file=sys.stderr)

    time.sleep(1)
