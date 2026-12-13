import hashlib , os

def H_trunc(data: bytes, n_bits: int) -> int:
    """SHA-256 tronqué à n_bits bits, retourné comme entier."""
    full = int.from_bytes(hashlib.sha256(data).digest(), "big")
    return full >> (256 - n_bits)
    
def find_second_preimage ( x : bytes , n_bits : int , max_tries : int = 5000000 ) :
	target = H_trunc (x , n_bits )
	tries = 0
	while tries < max_tries :
		x_prime = os.urandom (8)
		print(x_prime.hex())
		if x_prime != x and H_trunc( x_prime , n_bits ) == target :
			print ( f"\nSecond preimage found after { tries } tries : \nx'                                     = { x_prime.hex() }" )
			return x_prime
		tries += 1
	print ( "Not found within the try budget . " )
	return None

x0 = b"fixed_message_1"
x_prime=find_second_preimage ( x0 , n_bits =22)

if x_prime is not None:
    print(f"x                                      = { hashlib.sha256(x0).digest().hex()  }")
    print(f"x               ( hashed & truncated ) = { hex(H_trunc(x0, 22))[2:] }")
    print(f"x'              ( hashed & truncated ) = { hex(H_trunc(x_prime, 22))[2:] }")
    
    print("\n" + "="*60)
    print("VÉRIFICATION")
    print("="*60)
    print(f"x ≠ x' ? {x0 != x_prime} ")
    print(f"H(x) == H(x') ? {H_trunc(x0, 22) == H_trunc(x_prime, 22)} [✓]")
else:
    print("\n" + "="*60)
    print("/!\  ATTENTION")
    print("="*60)
    print("Aucune seconde préimage trouvée dans le budget de tentatives.")
    print("Impossible d'afficher x' car la fonction a retourné None.")
    print("Essayez avec n_bits plus petit (ex: 8, 12, 16) pour un test rapide.")
