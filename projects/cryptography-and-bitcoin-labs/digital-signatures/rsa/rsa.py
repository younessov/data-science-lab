#!/usr/bin/env python3

import hashlib
from sympy import randprime , isprime
from math import gcd

bit_length = 512
# 512 - bit primes -> 1024 - bit RSA modulus
p = randprime (2**( bit_length - 1) , 2** bit_length )
q = randprime (2**( bit_length - 1) , 2** bit_length )

while q == p :
	q = randprime (2**( bit_length - 1) , 2** bit_length )
	
assert isprime ( p ) and isprime ( q )

n = p * q
phi_n = ( p - 1) * ( q - 1)

'''
print ( f" p = { p } " )
print ( f" q = { q } " )
print ( f" n = p * q ({ n.bit_length() } bits ) " )
'''


e = 65537 # standard public exponent , must be coprime with phi_n
assert gcd (e , phi_n ) == 1
d = pow(e , -1 , phi_n )
# modular inverse of e mod phi_n ( Python >= 3.8)
assert ( e * d ) % phi_n == 1
'''
print ( f" e = { e } " )
print ( f" d has { d.bit_length() } bits " )
'''

def hash_to_Zn ( message : bytes , n : int ) -> int :
	digest = hashlib . sha256 ( message ) . digest ()
	return int.from_bytes( digest , "big" ) % n

message = b"Pay Bob 10 dirhams"
h = hash_to_Zn ( message , n )
#print( f"h = H( m ) mod n = { h } " )

# ===================================

def rsa_sign( message : bytes , d : int , n : int ) -> int :
	h = hash_to_Zn( message , n )
	return pow(h , d , n ) # sigma = h ^ d mod n

def rsa_verify( message : bytes , sigma : int , e : int , n : int ) -> bool :
	h = hash_to_Zn( message , n )
	return pow(sigma , e , n) == h # check sigma ^ e == h mod n

if __name__ == "__main__":
	#---------------------
	print ( f" p = { p } " )
	print ( f" q = { q } " )
	print ( f" n = p * q ({ n.bit_length() } bits ) " )
	
	print ( f" e = { e } " )
	print ( f" d has { d.bit_length() } bits " )
	print( f"h = H( m ) mod n = { h } " )
	#---------------------
	sigma = rsa_sign( message , d , n )
	print ( f"sigma = { sigma }" )

	assert rsa_verify ( message , sigma , e , n ) is True
	print ( " Signature verifies : True " )

	# Negative control : verification must fail on a tampered message
	assert rsa_verify ( b"Pay Bob 10000 dirhams" , sigma , e , n ) is False
	print ( " Tampered message correctly rejected " )
