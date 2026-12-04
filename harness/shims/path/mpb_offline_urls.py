"""Serve known plugin downloads from local copies so renders need no network.

manim-code-blocks-redux fetches GitHub's language colour table with
urllib.request.urlopen at import time. This wraps urlopen and answers that one
URL from mpb_github_colors.json (the 14 languages the plugin defines, copied from
https://github.com/ozh/github-colors, MIT). Every other URL goes to the real
urlopen. Turn it off with MPB_OFFLINE_URLS=0.
"""
import io
import os
import urllib.request

_HERE = os.path.dirname(os.path.abspath(__file__))
_LOCAL = {
    "https://raw.githubusercontent.com/ozh/github-colors/master/colors.json":
        os.path.join(_HERE, "mpb_github_colors.json"),
}


class _Response(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def install():
    real = urllib.request.urlopen
    if getattr(real, "_mpb_wrapped", False):
        return

    def urlopen(url, *args, **kwargs):
        key = url if isinstance(url, str) else getattr(url, "full_url", None)
        path = _LOCAL.get(key)
        if path:
            with open(path, "rb") as f:
                return _Response(f.read())
        return real(url, *args, **kwargs)

    urlopen._mpb_wrapped = True
    urllib.request.urlopen = urlopen
