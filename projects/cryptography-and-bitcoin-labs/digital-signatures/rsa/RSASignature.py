from SignatureScheme import SignatureScheme
from sympy import randprime, isprime
from rsa import hash_to_Zn
import hashlib

class RSASignature ( SignatureScheme ) :

	def __init__ ( self , bit_length : int = 512 , e : int = 65537) :
		self.bit_length = bit_length
		self.e = e
		self.pk , self.sk = self.keygen() 
		
	def hash_to_Zn ( message : bytes , n : int ) -> int :
		digest = hashlib.sha256( message ).digest()
		return int.from_bytes( digest , "big" ) % n
	
	def keygen ( self ) :
		p = randprime (2**( self.bit_length - 1) , 2** self.bit_length )
		q = randprime (2**( self.bit_length - 1) , 2** self.bit_length )
		
		while q == p :
			q = randprime(2**( self.bit_length - 1) , 2** self.bit_length )
			
		n = p * q
		phi_n = ( p - 1) * ( q - 1)
		d = pow( self.e , -1 , phi_n )
		return (n , self.e ) , d # pk , sk
		

	def sign ( self , d , message : bytes , n : int ) :
		h = hash_to_Zn( message , n )
		return pow(h , d , n )
		
	def verify( self , pk , message : bytes , sigma ) -> bool :
		n , e = pk
		h = hash_to_Zn( message , n )
		return pow( sigma , e , n ) == h

if __name__ == "__main__":		
	rsa = RSASignature(bit_length =512)
	( pk , sk ) = rsa.keygen ()
	n , e = pk
	sigma = rsa.sign(sk ,b"final check", n )
	assert rsa.verify(pk, b"final check" , sigma )
	print ( " RSA scheme OK " )
