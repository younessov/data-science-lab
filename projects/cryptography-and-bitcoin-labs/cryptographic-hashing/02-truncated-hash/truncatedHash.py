#!/usr/bin/env python3

import hashlib

def H_trunc ( data : bytes , n_bits : int ) -> int :	
	""" SHA -256 , truncated to the top n_bits bits , as an integer . """
	full = int.from_bytes(hashlib.sha256(data).digest(), "big" )
	return full >> (256 - n_bits )

# Example : truncate to 24 bits
print ( H_trunc( b"test", 24) )
