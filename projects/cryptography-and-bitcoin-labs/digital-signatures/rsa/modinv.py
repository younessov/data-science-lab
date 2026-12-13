#!/usr/bin/env python3

def solve(a, b, d):
	# 'a' joue le role de 'e' , 
	# 'b' joue le role de 'φ(N)' 
	# 'd' Pour generaliser : au lieu de resourdre aU + bV = 1 , 
	# On resoud aU + bV = c
	
    def modinv(a, b):

        old_r, r = a, b
        old_x, x = 1, 0
        old_y, y = 0, 1

        while r != 0:
            q = old_r // r

            old_r, r = r, old_r - q * r
            old_x, x = x, old_x - q * x
            old_y, y = y, old_y - q * y

        return old_r, old_x, old_y

    g, x, y = modinv(a, b)

    if d % g != 0:
        return None

    u = x * (d // g)
    v = y * (d // g)

    return u, v
    
a=int(input("e    = "))
b=int(input("φ(N) = "))
d=int(input("c = "))

u,v = solve(a, b, d)
print(f"d = {u}")
