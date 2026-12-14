import argparse
import heapq
import json
import os
import stat
from pathlib import Path

from duu import convert_size


def inspect_dir(root, limit_mib=None, top=5):
    total = count = 0
    largest = []
    errors = []

    def record(error):
        errors.append(str(error))

    for base, dirs, files in os.walk(root, onerror=record):
        for name in files:
            path = Path(base) / name
            try:
                info = path.lstat()
            except OSError as error:
                record(error)
                continue
            if not stat.S_ISREG(info.st_mode):
                continue
            total += info.st_size
            count += 1
            heapq.heappush(largest, (info.st_size, str(path.relative_to(root))))
            if len(largest) > top:
                heapq.heappop(largest)

    exceeded = limit_mib is not None and total >= limit_mib * 1024 ** 2
    code = 3 if errors else 2 if exceeded else 0
    return {
        "code": code, "files": count, "bytes": total, "size": convert_size(total),
        "limit_mib": limit_mib, "errors": errors,
        "largest": [{"path": name, "bytes": size} for size, name in sorted(largest, reverse=True)]
    }


def main():
    parser = argparse.ArgumentParser(description="检查目录容量并列出大文件")
    parser.add_argument("root", type=Path)
    parser.add_argument("--limit-mib", type=int)
    parser.add_argument("--top", type=int, default=5)
    args = parser.parse_args()
    if args.top < 1 or (args.limit_mib is not None and args.limit_mib < 1):
        parser.error("排名数量和容量阈值必须为正整数")
    result = inspect_dir(args.root, args.limit_mib, args.top)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result["code"]


if __name__ == "__main__":
    raise SystemExit(main())
