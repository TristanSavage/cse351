import numpy as np

A = np.array([[1,0],[0,0],[0,0],[1,1]])

print(A)

# print(len(A[:,0]))   # Iterate through rows

# print(len(A[0,:]))   # Iterate through columns
# print(len(A[:][0]))  # Iterate through columns
# print(len(A[0][:])) # Iterate through columns

total_arrangements = 0

for i, _ in enumerate(A[:,0]):
    for j, __ in enumerate(A[0,:]):
        if A[i,j] == 0:
        
            if j != (len(A[0,:]) - 1):
                if A[i,j+1] == 0:
                    total_arrangements += 1
                    print("inner j", A[i,j],A[i,j+1], i,j)

            if i != (len(A[:,0])) - 1:
                if A[i+1,j] == 0:
                    total_arrangements += 1
                    print("inner i" , A[i,j] ,A[i+1,j], i,j)

print(total_arrangements)