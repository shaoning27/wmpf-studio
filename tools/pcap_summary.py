"""只统计本地经典 PCAP 文件，不读取报文内容。"""
import argparse
import os
import struct
from pathlib import Path

import dpkt


def summarize(path):
    with path.open("rb") as stream:
        end = os.fstat(stream.fileno()).st_size
        fmt = dpkt.pcap
        header = fmt.FileHdr(stream.read(fmt.FileHdr.__hdr_len__))
        if header.magic in (fmt.PMUDPCT_MAGIC, fmt.PMUDPCT_MAGIC_NANO):
            packet = fmt.LEPktHdr
        elif header.magic in (fmt.TCPDUMP_MAGIC, fmt.TCPDUMP_MAGIC_NANO):
            packet = fmt.PktHdr
        else:
            raise ValueError("仅支持经典 PCAP 格式")
        count = captured = 0
        while stream.tell() < end:
            record = packet(stream.read(packet.__hdr_len__))
            if record.caplen > record.len or record.caplen > end - stream.tell():
                raise ValueError("报文长度异常或文件不完整")
            stream.seek(record.caplen, os.SEEK_CUR)
            count += 1
            captured += record.caplen
        return count, captured


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        count, captured = summarize(args.file)
    except (OSError, ValueError, dpkt.UnpackError, struct.error) as error:
        parser.error(str(error))
    print(f"报文数 {count}，已保存字节数 {captured}")
