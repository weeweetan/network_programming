#!/usr/bin/env python3
"""Compile and exercise the retained multicast/broadcast learning examples."""
import argparse
import socket
import subprocess
import tempfile
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def build(compiler, source, output):
    subprocess.run([
        compiler, '-std=c11', '-Wall', '-Wextra', '-Wpedantic', '-Werror',
        '-D_DEFAULT_SOURCE', str(ROOT / source), '-o', str(output),
    ], check=True)


def sender_check(binary, directory):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        receiver.bind(('127.0.0.1', 0))
        receiver.settimeout(6)
        process = subprocess.Popen(
            [str(binary), '127.0.0.1', str(receiver.getsockname()[1])],
            cwd=directory, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        try:
            messages = [receiver.recvfrom(1024)[0] for _ in range(2)]
            assert messages == [b'first\n', b'second\n'], messages
        finally:
            process.terminate()
            process.wait(timeout=3)


def receiver_check(binary):
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    probe.bind(('127.0.0.1', 0))
    port = probe.getsockname()[1]
    probe.close()
    process = subprocess.Popen(
        [str(binary), str(port)], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    try:
        time.sleep(0.2)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
            sender.sendto(b'first\n', ('127.0.0.1', port))
            sender.sendto(b'second\n', ('127.0.0.1', port))
        assert process.stdout.readline() == b'first\n'
        assert process.stdout.readline() == b'second\n'
    finally:
        process.terminate()
        process.wait(timeout=3)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cc', required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='network-news-') as directory:
        directory = Path(directory)
        (directory / 'news.txt').write_text('first\nsecond\n', encoding='ascii')
        multicast_sender = directory / 'news-sender'
        broadcast_sender = directory / 'news-sender-brd'
        broadcast_receiver = directory / 'news-receiver-brd'
        build(args.cc, 'news_sender.c', multicast_sender)
        build(args.cc, 'news_sender_brd.c', broadcast_sender)
        build(args.cc, 'news_receiver_brd.c', broadcast_receiver)
        sender_check(multicast_sender, directory)
        sender_check(broadcast_sender, directory)
        receiver_check(broadcast_receiver)
    print('legacy multicast/broadcast checks passed')


if __name__ == '__main__':
    main()
