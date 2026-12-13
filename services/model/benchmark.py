"""Measure a real, single-process cold load and image/text inference. No file paths in output."""

import argparse
import json
import platform
from time import perf_counter
from threading import Event, Thread
import psutil
import torch
from PIL import Image
from encoder import Encoder, MODEL


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image")
    parser.add_argument("text")
    args = parser.parse_args()
    process = psutil.Process()
    peak = [process.memory_info().rss]
    stop = Event()

    def sample():
        while not stop.wait(0.05):
            peak[0] = max(peak[0], process.memory_info().rss)

    monitor = Thread(target=sample, daemon=True)
    monitor.start()
    try:
        torch.cuda.reset_peak_memory_stats()
        t0 = perf_counter()
        encoder = Encoder()
        torch.cuda.synchronize()
        t1 = perf_counter()
        with Image.open(args.image) as image:
            a = encoder.encode(image, image=True)
            t2 = perf_counter()
            encoder.encode(image, image=True)
        t3 = perf_counter()
        b = encoder.encode(args.text)
        t4 = perf_counter()
        print(
            json.dumps(
                dict(
                    model=MODEL,
                    revision=encoder.revision,
                    gpu=torch.cuda.get_device_name(),
                    system=platform.system(),
                    torch=torch.__version__,
                    cuda=torch.version.cuda,
                    imageDims=len(a["vector"]),
                    textDims=len(b["vector"]),
                    coldSeconds=t1 - t0,
                    firstImageSeconds=t2 - t1,
                    warmImageSeconds=t3 - t2,
                    textSeconds=t4 - t3,
                    peakRssMiB=max(peak[0], getattr(process.memory_info(), "peak_wset", 0)) / 2**20,
                    peakCudaAllocatedMiB=torch.cuda.max_memory_allocated() / 2**20,
                    peakCudaReservedMiB=torch.cuda.max_memory_reserved() / 2**20,
                ),
                indent=2,
            )
        )
    finally:
        stop.set()
        monitor.join()


if __name__ == "__main__":
    main()
