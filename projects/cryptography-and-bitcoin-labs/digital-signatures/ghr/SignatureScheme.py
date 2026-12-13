class SignatureScheme :
	""" Common shape for every scheme implemented in this lab . """

	def keygen ( self ) :
		""" Return ( public_key , secret_key ) . """
		raise NotImplementedError

	def sign ( self , sk , message : bytes ) :
		""" Return a signature sigma over ‘ message ‘ , using secret key sk . """
		raise NotImplementedError

	def verify ( self , pk , message : bytes , sigma ) -> bool :
		""" Return True iff sigma is a valid signature on message under pk . """
		raise NotImplementedError
