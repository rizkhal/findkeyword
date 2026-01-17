import argparse
import inspect
import asyncio


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--platform", required=True, choices=["x", "youtube"])
    args, remaining_args = parser.parse_known_args()

    if args.platform == "x":
        from x.app import main as run_x
        func = run_x
    else:
        from youtube.app import main as run_youtube
        func = run_youtube

    # kalau func async -> pakai asyncio
    if inspect.iscoroutinefunction(func):
        asyncio.run(func(remaining_args))
    else:
        func(remaining_args)


if __name__ == "__main__":
    main()
