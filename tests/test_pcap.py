import struct
import tempfile
import unittest
from pathlib import Path

import dpkt
from tools.pcap_summary import summarize


class SummaryTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "测试 sample.pcap"

    def test_writer(self):
        with self.path.open("wb") as stream:
            writer = dpkt.pcap.Writer(stream)
            writer.writepkt(b"abc")
            writer.writepkt(b"de")
        self.assertEqual(summarize(self.path), (2, 5))

    def test_endianness(self):
        for order in ["<", ">"]:
            header = struct.pack(order + "IHHIIII", 0xa1b23c4d, 2, 4, 0, 0, 65535, 1)
            self.path.write_bytes(header)
            self.assertEqual(summarize(self.path), (0, 0))
            record = struct.pack(order + "IIII", 0, 0, 2, 10)
            self.path.write_bytes(header + record + b"ab")
            self.assertEqual(summarize(self.path), (1, 2))
            self.path.write_bytes(header + record + b"a")
            with self.assertRaises(ValueError):
                summarize(self.path)

    def test_invalid(self):
        for data in [b"", b"bad", bytes(24)]:
            self.path.write_bytes(data)
            with self.assertRaises((ValueError, dpkt.UnpackError)):
                summarize(self.path)
