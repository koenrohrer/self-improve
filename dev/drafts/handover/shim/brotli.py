"""stands in for the brotli package when reading .woff2: Node's own zlib unpacks it"""
import subprocess
error = RuntimeError
def decompress(data):
    return subprocess.run(["node", "-e", "const b=[];process.stdin.on('data',d=>b.push(d)).on('end',()=>process.stdout.write(require('zlib').brotliDecompressSync(Buffer.concat(b))))"], input=bytes(data), capture_output=True, check=True).stdout
