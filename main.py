import os
import sys
import argparse
from dotenv import load_dotenv
from downloader import ACMICPCDownloader


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="Download accepted ACMICPC submissions")
    parser.add_argument(
        "--username", "-u",
        default=os.getenv("ACMICPC_USERNAME"),
        help="ACMICPC username (default: $ACMICPC_USERNAME)",
    )
    parser.add_argument(
        "--cookies", "-c",
        default="cookies.txt",
        help="Path to cookies file — paste the Cookie: header value from browser DevTools (default: cookies.txt)",
    )
    parser.add_argument(
        "--output", "-o",
        default="solutions",
        help="Output directory (default: solutions/)",
    )
    parser.add_argument(
        "--delay", "-d",
        type=float,
        default=1.0,
        help="Seconds between requests (default: 1.0)",
    )
    args = parser.parse_args()

    if not args.username:
        print("Error: username is required. Set ACMICPC_USERNAME in .env or use --username.")
        sys.exit(1)

    try:
        downloader = ACMICPCDownloader(
            username=args.username,
            cookies_path=args.cookies,
            output_dir=args.output,
            delay=args.delay,
        )
        downloader.run()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except RuntimeError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
