"""Explicit, sequential SEC bulk download. Stops on HTTP errors; no bypass/retries."""
import argparse
import os
import time
import urllib.request
import zipfile
from pathlib import Path

from venture_sourcing.sec import SEC_DATA


class SecOnlyRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        from urllib.parse import urlparse
        parsed = urlparse(newurl)
        if parsed.scheme != "https" or parsed.hostname not in {"www.sec.gov", "sec.gov"}:
            raise ValueError("Unexpected non-SEC redirect; stopping")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, required=True)
    parser.add_argument("--quarters", type=int, nargs="+", choices=range(1, 5), default=[1, 2, 3, 4])
    parser.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT"))
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "data/sec/archives")
    args = parser.parse_args()
    if not args.user_agent or "\n" in args.user_agent or "\r" in args.user_agent:
        parser.error("Set SEC_USER_AGENT to a descriptive project name and real contact information")
    if not 2008 <= args.year <= 2100:
        parser.error("Invalid dataset year")
    args.output.mkdir(parents=True, exist_ok=True)
    opener = urllib.request.build_opener(SecOnlyRedirect())
    for quarter in sorted(set(args.quarters)):
        filename = f"{args.year}q{quarter}_d.zip"
        destination = args.output / filename
        if destination.exists():
            if not zipfile.is_zipfile(destination):
                raise ValueError(f"Invalid cached ZIP: {destination}")
            print(f"Using existing archive: {destination}")
            continue
        request = urllib.request.Request(SEC_DATA + filename, headers={"User-Agent": args.user_agent})
        with opener.open(request, timeout=60) as response:
            payload = response.read(25_000_001)
        if len(payload) > 25_000_000:
            raise ValueError("Archive exceeds 25 MB limit")
        import io
        if not zipfile.is_zipfile(io.BytesIO(payload)):
            raise ValueError("SEC response is not a ZIP; stopping")
        # Exclusive creation prevents an accidental overwrite of a cached source.
        with destination.open("xb") as target:
            target.write(payload)
        print(f"Downloaded: {destination}")
        time.sleep(1)  # <=1 request/second in this single-process downloader.


if __name__ == "__main__":
    main()
