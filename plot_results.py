import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from matplotlib.axes import Axes


def plot_h3_rx(df: pd.DataFrame, ax: Axes | None = None, pps=400):
    df["time_diff"] = df["timestamp"].diff()
    df["packets_diff"] = df["rx_packets"].diff()
    df["pps"] = df["packets_diff"] / df["time_diff"]
    df["pps"] = df["pps"].fillna(0)

    df.loc[df["pps"] < 0, "pps"] = 0

    df["relative_time"] = df["timestamp"] - df["timestamp"].iloc[0]

    QCMP_values = df["pps"].to_list()
    time = df["relative_time"].to_list()

    QCMP_df = pd.DataFrame({'values': QCMP_values})
    QCMP_ma = QCMP_df.rolling(window=10, min_periods=1).mean()

    queue = 0
    QCMP_drops = []
    for i in QCMP_values:
        queue += pps - i
        QCMP_drops.append(max(0, queue - 100))
        queue = min(queue, 100)


    QCMP_drops_df = pd.DataFrame({'values': QCMP_drops})
    QCMP_drops_ma = QCMP_drops_df.rolling(window=10, min_periods=1).mean()

    standalone = ax is None

    if standalone:
        fig, ax = plt.subplots(figsize=(8, 8))

    ax.set_xlim(left=0, right=max(time))
    ax.set_ylim(bottom=0, top=pps+20)
    ax.plot(time, QCMP_ma, color='b', label = "QCMP")
    ax.axhline(QCMP_df["values"].mean(), linestyle="--", alpha=0.6, color="g", label="QCMP mean")
    ax.plot(time, QCMP_drops_ma, color='b', label = "QCMP Drops", linestyle='--')
    ax.axhline(QCMP_drops_df["values"].mean(), linestyle="--", alpha=0.6, color="g", label="QCMP drops mean")
    # ax.set_title("Packets per Second")
    ax.legend(loc=4, bbox_to_anchor=(1, 0.1))
    ax.grid(alpha=0.3)
    ax.set_xlabel('Time (s)')
    ax.set_ylabel('Packets per Second')

    if standalone:
        return fig
    return None


def plot_path_weights(df: pd.DataFrame, ax: Axes | None = None):
    df["relative_time"] = df["timestamp"] - df["timestamp"].iloc[0]

    standalone = ax is None
    if standalone:
        fig, ax = plt.subplots(figsize=(8,8))

    ax.set_xlim(left=0, right=max(df["relative_time"]))
    ax.set_ylim(bottom=0, top=110)
    ax.set_yticks(np.arange(0, 110, 10))
    ax.plot(df["relative_time"], df["path1_weight"].rolling(window=10, min_periods=1).mean(), color="b", label="path1")
    ax.axhline(df["path1_weight"].mean(), linestyle="--", alpha=0.6, color="b", label="path1 mean")
    ax.plot(df["relative_time"], df["path2_weight"].rolling(window=10, min_periods=1).mean(), color="g", label="path2")
    ax.axhline(df["path2_weight"].mean(), linestyle="--", alpha=0.6, color="g", label="path2 mean")
    # ax.set_title("Path Weights")
    ax.legend(loc=4, bbox_to_anchor=(1, 0.1))
    ax.grid(alpha=0.3)
    ax.set_xlabel('Time (s)')
    ax.set_ylabel('Path Weight')

    if standalone:
        return fig
    return None


def plot_path_queues(df: pd.DataFrame, ax: Axes | None = None):
    df["relative_time"] = df["timestamp"] - df["timestamp"].iloc[0]

    standalone = ax is None
    if standalone:
        fig, ax = plt.subplots(figsize=(8,8))

    ax.set_xlim(left=0, right=max(df["relative_time"]))
    ax.plot(df["relative_time"], df["path1_queue"], color="b", label="path1")
    ax.plot(df["relative_time"], df["path2_queue"], color="g", label="path2")
    # ax.set_title("Path Queues")
    ax.legend(loc=4, bbox_to_anchor=(1, 0.1))
    ax.grid(alpha=0.3)
    ax.set_xlabel('Time (s)')
    ax.set_ylabel('Path Queue')

    if standalone:
        return fig
    return None

def plot_path_deq_time(
    df: pd.DataFrame,
    ax: Axes | None = None
):
    df["path1_deq_time_ms"] = (
        df["path1_deq_time_us"] /
        1_000
    )

    df["path2_deq_time_ms"] = (
        df["path2_deq_time_us"] /
        1_000
    )

    df["relative_time"] = df["timestamp"] - df["timestamp"].iloc[0]

    standalone = ax is None
    if standalone:
        fig, ax = plt.subplots(
            figsize=(8, 8)
        )

    ax.plot(
        df["relative_time"],
        df["path1_deq_time_ms"].rolling(
            window=10,
            min_periods=1
        ).mean(),
        label="path1"
    )

    ax.plot(
        df["relative_time"],
        df["path2_deq_time_ms"].rolling(
            window=10,
            min_periods=1
        ).mean(),
        label="path2"
    )

    ax.axhline(
        10,
        linestyle="--",
        linewidth=1.5,
        label="10 ms threshold"
    )

    ax.set_xlim(
        left=0,
        right=max(df["relative_time"])
    )

    ax.set_ylim(
        bottom=0
    )

    ax.set_xlabel(
        "Time (s)"
    )

    ax.set_ylabel(
        "Dequeue Time (ms)"
    )

    ax.legend(
        loc=4,
        bbox_to_anchor=(1, 0.1)
    )

    ax.grid(alpha=0.3)

    if standalone:
        return fig

    return None


def plot_throughput(df: pd.DataFrame, ax: Axes | None = None):
    df["time_diff"] = df["timestamp"].diff()
    df["bytes_diff"] = df["rx_bytes"].diff()

    df["mbps"] = (df["bytes_diff"] * 8) / (df["time_diff"] * 1_000_000)
    df["mbps_drop"] = (df["mbps"].shift(1) - df["mbps"]).clip(lower=0)
    df["mbps"] = df["mbps"].fillna(0)
    df["relative_time"] = df["timestamp"] - df["timestamp"].iloc[0]

    mean_mbps = df["mbps"].mean()
    mean_mbps_drop = df["mbps_drop"].mean()

    standalone = ax is None
    if standalone:
        fig, ax = plt.subplots(figsize=(8,8))

    ax.set_xlim(left=0, right=max(df["relative_time"]))
    ax.plot(df["relative_time"], df["mbps"], color="b", label="throughput")
    ax.axhline(mean_mbps, color="c", linestyle="--", linewidth=1.5, label=f"mean throughput ({mean_mbps:.2f} mbps)")

    ax.plot(df["relative_time"], df["mbps_drop"], color="r", label="throughput drop")
    ax.axhline(mean_mbps_drop, color="g", linestyle="--", linewidth=1.5, label=f"mean throughput drop ({mean_mbps_drop:.2f} mbps)")
    ax.fill_between(df["relative_time"], df["mbps_drop"], color="r", alpha=0.25)

    ax.legend(loc=4, bbox_to_anchor=(1, 0.1))
    ax.grid(alpha=0.3)
    ax.set_xlabel('Time (s)')
    ax.set_ylabel('throughput (mbps)')

    if standalone:
        return fig

    return None


def _plot_each():
    pass

def _plot_all():
    pass

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("-o", "--output-dir", help="Output dir to store plotted results", required=True)
    parser.add_argument("-P", "--pps", help="Packets per second", type=int, required=False)
    parser.add_argument("-T", "--title", help="Path to h3 rx stat csv data", type=str, required=False)
    parser.add_argument("data_dir_path", help="Path to data dir")

    args = parser.parse_args()

    data_dir = Path(args.data_dir_path)

    output_dir = Path(args.output_dir)
    h3_rx_stat_path = data_dir / "h3_rx_stats.csv"
    path_weights_path = data_dir / "path_weights.csv"

    output_dir.mkdir(parents=True, exist_ok=True)

    h3_rx_stat_df = pd.read_csv(h3_rx_stat_path)
    path_weights_df = pd.read_csv(path_weights_path)

    fig1 = plot_h3_rx(h3_rx_stat_df, pps=args.pps)
    fig1.tight_layout()
    fig1.savefig(output_dir / "pps.png", dpi=300)
    plt.close(fig1)

    fig2 = plot_path_weights(path_weights_df)
    fig2.tight_layout()
    fig2.savefig(output_dir / "path_weight.png", dpi=300)
    plt.close(fig2)

    # fig3 = plot_path_queues(path_weights_df)
    fig3 = plot_path_deq_time(path_weights_df)
    fig3.tight_layout()
    fig3.savefig(output_dir / "path_deq_time.png", dpi=300)
    plt.close(fig3)

    fig4 = plot_throughput(h3_rx_stat_df)
    fig4.tight_layout()
    fig3.savefig(output_dir / "throughput.png", dpi=300)
    plt.close(fig4)

    fig = plt.figure(figsize=(14, 5*2))
    gs = fig.add_gridspec(2, 2)
    # axes = gs.subplots(sharex=True)

    ax_h3 = fig.add_subplot(gs[0, 0])
    ax_throughput = fig.add_subplot(gs[1, 0])
    ax_weights = fig.add_subplot(gs[0, 1])
    ax_queues = fig.add_subplot(gs[1, 1], sharex=ax_weights)

    plot_h3_rx(h3_rx_stat_df, ax=ax_h3, pps=args.pps)
    plot_throughput(h3_rx_stat_df, ax=ax_throughput)
    plot_path_weights(path_weights_df, ax=ax_weights)
    plot_path_deq_time(path_weights_df, ax=ax_queues)

    if args.title is not None:
        fig.suptitle(args.title)
    fig.tight_layout()

    fig.savefig(output_dir / "all.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
