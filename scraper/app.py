import argparse
import asyncio

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--platform", required=True, choices=["x", "youtube"])
    args = parser.parse_args()

    if args.platform == "x":
        from x.app import main as run_x
        asyncio.run(run_x("x"))
    else:
        from youtube.app import main as run_youtube
        asyncio.run(run_youtube("youtube"))

if __name__ == "__main__":
    main()
