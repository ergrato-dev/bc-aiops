"""Ejecuta un fallo oculto: run.py LETRA. Leerlo antes de diagnosticar te quita el ejercicio.

Qué fallo corresponde a cada letra depende del slug de dominio.json.
"""

import json
import multiprocessing
import os
import random
import socket
import subprocess
import sys
import time
from pathlib import Path

LETTERS = "ABCDE"
FAULTS = ["cpu", "memoria", "disco", "procesos", "red"]


def answers(slug):
    return dict(zip(LETTERS, random.Random(slug).sample(FAULTS, len(FAULTS)), strict=True))


def spin(turns):
    for _ in range(turns):
        sum(range(10_000))


def cpu():
    workers = [multiprocessing.Process(target=spin, args=(4_000,)) for _ in range(4)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()


def hoard():
    blocks = []
    while True:
        blocks.append(b"x" * 8 * 1024 * 1024)
        time.sleep(0.05)


def memoria():
    worker = multiprocessing.Process(target=hoard)
    worker.start()
    worker.join()
    if worker.exitcode != 0:
        raise RuntimeError


kept = []


def disco():
    if not kept:
        kept.append(open("/work/cache.tmp", "wb", buffering=0))
        os.remove("/work/cache.tmp")
    while True:
        kept[0].write(b"x" * 1024 * 1024)


def procesos():
    while True:
        kept.append(subprocess.Popen(["sleep", "3600"]))


def red():
    if not kept:
        kept.append(socket.create_server(("127.0.0.1", 9100), backlog=1))
    waiting = []
    try:
        for _ in range(4):
            waiting.append(socket.create_connection(("127.0.0.1", 9100), timeout=3))
    finally:
        for client in waiting[2:]:
            client.close()


def main():
    slug = json.loads(Path("/dominio.json").read_text())["slug"]
    fault = globals()[answers(slug)[sys.argv[1]]]
    turn = 0
    while True:
        turn += 1
        start = time.monotonic()
        try:
            fault()
            result = "completada"
        # El trabajo oculta la causa a propósito: encontrarla es tu tarea.
        except Exception:
            result = "fallida"
        print(f"vuelta {turn}: {result} en {time.monotonic() - start:.1f} s", flush=True)
        time.sleep(1)


if __name__ == "__main__":
    main()
