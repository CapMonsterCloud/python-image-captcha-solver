"""Solve a text image captcha in Python with the CapMonster Cloud ImageToText SDK.

Usage:
    export CAPMONSTER_API_KEY=your_key
    python examples/solve_image_captcha.py                          # built-in demo image
    python examples/solve_image_captcha.py captcha.png --numeric
    python examples/solve_image_captcha.py https://site.example/captcha.jpg --case
"""
from __future__ import annotations

import argparse
import asyncio

from capmonstercloudclient import CapMonsterClient, ClientOptions
from capmonstercloudclient.requests import ImageToTextRequest

from image_utils import check_size, load_image, make_demo_captcha, require_api_key


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("source", nargs="?", help="file path, image URL or data URI")
    p.add_argument("--numeric", action="store_true", help="answer contains digits only")
    p.add_argument("--case", action="store_true", help="answer is case-sensitive")
    p.add_argument("--math", action="store_true", help="image shows an expression to calculate")
    p.add_argument("--module", default=None, help="optional recognition module name")
    a = p.parse_args()

    image = check_size(load_image(a.source) if a.source else make_demo_captcha())
    request = ImageToTextRequest(image_bytes=image, numeric=1 if a.numeric else None,
                                 case=a.case or None, math=a.math or None, module_name=a.module)
    client = CapMonsterClient(options=ClientOptions(api_key=require_api_key()))
    solution = asyncio.run(client.solve_captcha(request))
    print(f"answer: {solution['text']}")


if __name__ == "__main__":
    main()
