"""Serve the local build with HTTP byte ranges for seeking in the film."""
from argparse import ArgumentParser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re

class Handler(SimpleHTTPRequestHandler):
    def send_head(self):
        self.remaining = None
        path = Path(self.translate_path(self.path))
        match = re.fullmatch(r'bytes=(\d*)-(\d*)', self.headers.get('Range', ''))
        if not match or not path.is_file() or path.suffix not in ('.mp4', '.m4a'):
            return super().send_head()
        total = path.stat().st_size
        left, right = match.groups()
        start = int(left) if left else max(0, total-int(right or 0))
        end = min(total-1, int(right)) if left and right else total-1
        if start > end:
            self.send_response(416)
            self.send_header('Content-Range', f'bytes */{total}')
            self.end_headers()
            return None
        stream = path.open('rb')
        stream.seek(start)
        self.remaining = end-start+1
        self.send_response(206)
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Type', self.guess_type(str(path)))
        self.send_header('Content-Range', f'bytes {start}-{end}/{total}')
        self.send_header('Content-Length', str(self.remaining))
        self.end_headers()
        return stream

    def copyfile(self, source, output):
        try:
            if self.remaining is None:
                return super().copyfile(source, output)
            while self.remaining:
                block = source.read(min(65536, self.remaining))
                if not block:
                    return
                output.write(block)
                self.remaining -= len(block)
        except (ConnectionResetError, BrokenPipeError):
            pass  # A video player may cancel a range when seeking.

if __name__ == '__main__':
    options = ArgumentParser(description=__doc__)
    options.add_argument('--port', default=8000, type=int)
    args = options.parse_args()
    directory = Path(__file__).resolve().parent.parent/'build/pages'
    if not (directory/'atlas.html').exists():
        options.error('Run python3 portfolio/setup.py first')
    ThreadingHTTPServer.request_queue_size = 128
    print(f'Open http://127.0.0.1:{args.port}/', flush=True)
    ThreadingHTTPServer(('127.0.0.1',args.port),partial(Handler,directory=str(directory))).serve_forever()
