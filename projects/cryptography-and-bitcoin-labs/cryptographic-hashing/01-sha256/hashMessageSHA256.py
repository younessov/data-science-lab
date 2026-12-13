#!/usr/bin/env python3

import hashlib

def H( data : bytes ) -> bytes :
	""" SHA -256 hash , returned as raw bytes (32 bytes = 256 bits ) . """
	return hashlib.sha256(data).digest()

m = b"Hello, Merkle !"
digest = H(m)
print ( f"H(m) = { digest.hex() } ({ len(digest)*8} bits )" )

# Sanity check : hashing is deterministic
assert H (m) == H (m)
# Sanity check : a 1 - bit change scrambles the whole output ( avalanche effect )
print ( f"H(m') = { H(b'Hello, Merkle.').hex() }" )
