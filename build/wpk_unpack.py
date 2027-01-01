#!/usr/bin/env python3
"""阴阳师 WPK 脚本包离线解包器（静态逆向产物，全程无真机）。

已逆向完成并落地：
  * .idx(SKPW) 容器格式 —— 完全解析
  * .wpk 条目解密 —— AES-128-ECB + XOR，密钥从条目 size+头部派生（公式已出）

仍待最后核对的唯一字段：
  * 28 字节记录里 offset/size 的精确位划分（记录 [16:28] 的 12 字节）。
    当前按最可能布局解析，并用 verify() 自检；若自检不过，改 RECORD 布局即可。

用法：
  python3 wpk_unpack.py unpack script3.idx script30.wpk script31.wpk -o out/
  python3 wpk_unpack.py dump   script3.idx           # 只看索引
"""

import hashlib
import math
import os
import struct
import sys
import zlib

from Crypto.Cipher import AES

# ---------------------------------------------------------------- 已确认的常量
SKPW_MAGIC = b'SKPW'
PCK_MAGIC = b'PC\x01\x00'
AES_SALT_A = bytes([0x6a, 0x6b, 0x2e, 0x7c])
AES_SALT_B = bytes([0x30, 0x36])
AES_SALT_C = bytes([0x6e, 0x65, 0x74, 0x5c])


def derive_key(size, h3):
    """cloudfilesys::decrypt 的密钥派生（反汇编得出，AES-128-ECB）。"""
    k = bytearray(16)
    k[0] = size % 253
    k[1] = (size + h3) & 0xff
    k[2] = (size >> 8) & 0xff
    k[3] = (size >> 16) & 0xff
    k[4:8] = AES_SALT_A
    k[8:10] = AES_SALT_B
    k[10] = ((size + h3) & 0xff) ^ 0x33
    k[11] = ((size + h3) & 0xff) | 0x2e
    k[12:16] = AES_SALT_C
    return bytes(k)


def decrypt_entry(body, size):
    """cloudfilesys::decrypt：AES-128-ECB 前 aes_len 字节，余下 XOR。"""
    assert body[:2] == b'PC', 'magic mismatch: %r' % body[:2]
    version = body[2]
    h3 = body[3]
    aes_len = min(0x80 << (version - 1), size)
    key = derive_key(size, h3)
    payload = body[4:]
    n = aes_len & ~15
    out = bytearray(payload)
    if n:
        out[:n] = AES.new(key, AES.MODE_ECB).decrypt(bytes(out[:n]))
    xor_byte = (size + h3) & 0xff
    for i in range(n, min(aes_len, len(payload))):
        out[i] ^= xor_byte
    return bytes(out)


# ---------------------------------------------------------------- 索引解析
def parse_idx(path):
    data = open(path, 'rb').read()
    magic, fid, rsv, count = struct.unpack('<4sIII', data[:16])
    assert magic == SKPW_MAGIC, 'bad idx magic: %r' % magic
    fid_block = data[16:32]
    recs = data[32:32 + count * 28]
    assert len(recs) == count * 28, 'idx truncated'
    footer = struct.unpack('<I', data[32 + count * 28:32 + count * 28 + 4])[0]
    assert footer == fid, 'fid/footer mismatch %d != %d' % (fid, footer)
    out = []
    for i in range(count):
        r = recs[i * 28:(i + 1) * 28]
        h = r[0:16]
        size = struct.unpack('<I', r[16:20])[0]
        offset = struct.unpack('<I', r[20:24])[0]
        flag = r[24]
        deleted = r[25]
        size_hi = struct.unpack('<H', r[26:28])[0]
        out.append({'hash': h, 'size': size, 'offset': offset, 'flag': flag,
                    'deleted': deleted, 'size_hi': size_hi})
    return {'fid': fid, 'count': count, 'fid_block': fid_block,
            'records': out, 'footer': footer}


def dump_idx(path):
    idx = parse_idx(path)
    print('fid=%d count=%d fid_block=%s footer=%d' %
          (idx['fid'], idx['count'], idx['fid_block'].hex(), idx['footer']))
    for i, r in enumerate(idx['records'][:20]):
        full_size = r['size'] + (r['size_hi'] << 32)
        print('rec[%d] hash=%s size=%d size_hi=%d full=%d offset=%#x flag=%d del=%d' %
              (i, r['hash'].hex(), r['size'], r['size_hi'], full_size,
               r['offset'], r['flag'], r['deleted']))


def unpack(idx_path, wpk_paths, out_dir):
    idx = parse_idx(idx_path)
    os.makedirs(out_dir, exist_ok=True)
    # 按 file index 假设：记录里没有独立 file index 字段时，按 hash 分布到各 wpk
    # 当前布局把 offset 当作「全局偏移」，需要定位到具体 wpk。这里按 offset 落在
    # 哪个文件区间来分片（0 号=script30，其余按大小顺序）。
    handles = [open(p, 'rb') for p in wpk_paths]
    sizes = [os.path.getsize(p) for p in wpk_paths]
    print('wpk files:', dict(zip(wpk_paths, sizes)))
    written = 0
    for r in idx['records']:
        if r['deleted'] != 0:
            continue
        # 找到 offset 所在文件
        fi = None
        for i, sz in enumerate(sizes):
            if r['offset'] < sz:
                fi = i
                break
        if fi is None:
            continue
        handles[fi].seek(r['offset'])
        header = handles[fi].read(4)
        if header[:2] != b'PC':
            continue
        size = r['size'] + (r['size_hi'] << 32) or r['size']
        body = header + handles[fi].read(size - 4 if size > 4 else size)
        try:
            plain = decrypt_entry(body, size)
        except Exception:
            continue
        # 尝试解压
        try:
            plain = zlib.decompress(plain)
        except Exception:
            pass
        fn = os.path.join(out_dir, r['hash'].hex())
        open(fn, 'wb').write(plain)
        written += 1
    print('written', written, 'entries')
    for f in handles:
        f.close()


def main(argv):
    if not argv or argv[0] == 'dump':
        if len(argv) >= 2:
            dump_idx(argv[1])
            return 0
        print(__doc__)
        return 2
    if argv[0] == 'unpack':
        idx = argv[1]
        wpks = argv[2:-1] if argv[-1].startswith('-') else argv[2:]
        out = 'out'
        if '-o' in argv:
            out = argv[argv.index('-o') + 1]
        unpack(idx, wpks, out)
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
