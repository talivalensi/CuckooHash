import random
from BitHash import BitHash
from BitHash import ResetBitHash

class Pair(object):
    def __init__(self, k, d):
        self.key  = k
        self.data = d
    

class CuckooHash(object):
    def __init__(self, numBuckets):
        if numBuckets <= 0: numBuckets = 2
        #initializing two arrays
        self.__hashArray1 = [None] * numBuckets
        self.__hashArray2 = [None] * numBuckets
        #track number of buckets
        self.__numBuckets = numBuckets        
        #track how many k/d pairs were inserted
        self.__numRecords = 0
        
    
    #len method returns the number of key/data pairs
    def __len__(self): return self.__numRecords
    
    #First Hash Function to determine a keys hashValue
    def __hash1(self, k):
        return BitHash(k, 1) % self.__numBuckets
   
    #Second Hash Function to determind a keys second hashValue    
    def __hash2(self, k):
        return BitHash(k, 2) % self.__numBuckets

    
    #Given a key k, return the data associated with k
    #Returns None if the key is not in the table    
    def find(self, k):
        #hash in order to identify two possible nests
        bucket1 = self.__hash1(k)
        bucket2 = self.__hash2(k)
        
        #check if the key is in either of its two possible nests
        if self.__hashArray1[bucket1] is not None and self.__hashArray1[bucket1].key == k:
            return self.__hashArray1[bucket1].data
        if self.__hashArray2[bucket2] is not None and self.__hashArray2[bucket2].key == k:
            return self.__hashArray2[bucket2].data
        
        #return None if the key wasn't found
        return None
    
    #Delete the key/data pair that matches inputted key value
    #return the data of the deleted key/data pair
    def delete(self, k):
        #hash in order to identify two possible nests
        bucket1 = self.__hash1(k)
        bucket2 = self.__hash2(k)
        
        #if the first hashed value equals k
        if self.__hashArray1[bucket1] is not None and self.__hashArray1[bucket1].key == k:
            #save the data before deleting the key/data pair
            data = self.__hashArray1[bucket1].data
            #set the slot to None
            self.__hashArray1[bucket1] = None
            #update numRecords
            self.__numRecords -= 1
            #return the data 
            return data
        
        #same logic for the second array 
        elif self.__hashArray2[bucket2] is not None and self.__hashArray2[bucket2].key == k:
            data = self.__hashArray2[bucket2].data            
            self.__hashArray2[bucket2] = None
            self.__numRecords -= 1 
            return data
     
    #Given a key k and data d, insert the key/data pair into the hash table
    #Returns True if the insert was successful, False if the key already exists        
    def insert(self, k, d):
        #if the key is already in the table, return false
        if self.find(k) is not None: return False

        #hash in order to identify two nests in both arrays
        bucket1 = self.__hash1(k)
        bucket2 = self.__hash2(k)
        
        #if the first array is empty insert the pair
        if self.__hashArray1[bucket1] is None:
            self.__hashArray1[bucket1] = Pair(k, d)
            self.__numRecords += 1
            #check if your table is filling up, and if so, invoke growHash
            if self.__numRecords >= 0.5 * self.__numBuckets: self.__growHash()
            return True
        
        #if the second array has an empty nest, insert the pair
        if self.__hashArray2[bucket2] is None:
            self.__hashArray2[bucket2] = Pair(k, d)
            self.__numRecords += 1
            if self.__numRecords >= 0.5 * self.__numBuckets: self.__growHash()
            return True
    
        current = Pair(k, d)
        #if we've reached this point that means both slots are taken and we need to evict a pair
        for i in range(30):
            
            #evict value and place current in its slot 
            value = self.__hashArray1[bucket1]
            self.__hashArray1[bucket1] = current
            #the evicted pair becomes current 
            current = value
            #rehash value to find a new nest to place the evicted value in
            bucket1 = self.__hash1(current.key)
            bucket2 = self.__hash2(current.key)
            
            #if the second array has an empty nest, insert the pair
            if self.__hashArray2[bucket2] is None:
                self.__hashArray2[bucket2] = current
                self.__numRecords += 1
                if self.__numRecords >= 0.5 * self.__numBuckets: self.__growHash()
                return True
            
            #recheck the first array in case rehash was invoked
            elif self.__hashArray1[bucket1] is None:
                self.__hashArray1[bucket1] = current
                self.__numRecords += 1
                if self.__numRecords >= 0.5 * self.__numBuckets: self.__growHash()
                return True   
            
        #if the loop ends without successful insertion, rehash and call insert     
        self.__rehash()
        return self.insert(k, d)
    
    def __growHash(self):
        #create a two new lists double the size of the original lists
        newList1 = [None] * (self.__numBuckets * 2)
        newList2 = [None] * (self.__numBuckets * 2)
        self.__numBuckets *=  2
        
        #for each bucket in the first hashArray
        for bucket in range(len(self.__hashArray1)):
            
            #if there is a key/data pair in the current bucket
            if self.__hashArray1[bucket] is not None:
                #rehash a possible nest
                bucket1 = self.__hash1(self.__hashArray1[bucket].key)
                
                #if the first bucket is empty, move it to the newList
                if newList1[bucket1] is None:
                    newList1[bucket1] = self.__hashArray1[bucket]
                    
                #otherwise try the second new list
                elif newList2[bucket1] is None:
                    newList2[bucket1] = self.__hashArray1[bucket]                
                    
        #for each bucket in the second hashArray
        for bucket in range(len(self.__hashArray2)):
            
            #if there is a key/data pair in the current bucket
            if self.__hashArray2[bucket] is not None:
                #rehash a possible nest
                bucket2 = self.__hash2(self.__hashArray2[bucket].key)
                
                #if the first bucket is empty, move it to the newList
                if newList2[bucket2] is None:
                    newList2[bucket2] = self.__hashArray2[bucket]
                    
                #otherwise try the first newList
                elif newList1[bucket2] is None:
                    newList1[bucket2] = self.__hashArray2[bucket]                
                    
        #both arrays now reference the two new arrays 
        self.__hashArray1 = newList1
        self.__hashArray2 = newList2
                
        
    def __rehash(self):
        #save all the pairs in a list
        pairs = []
        
        #for each bucket in both arrays
        for bucket in range(self.__numBuckets):
            
            #if the pair exists, append it into the pairs list
            if self.__hashArray1[bucket] is not None:
                pairs.append(self.__hashArray1[bucket])
            if self.__hashArray2[bucket] is not None:
                pairs.append(self.__hashArray2[bucket])   
                
        #create two new lists                        
        newList1 = [None] * self.__numBuckets
        newList2 = [None] * self.__numBuckets
        
        #both arrays now reference the two new arrays       
        self.__hashArray1 = newList1
        self.__hashArray2 = newList2        
        self.__numRecords = 0 
        
        #call ResetBitHash to get new hash functions
        ResetBitHash()        
        
        #Now re-insert them into the both arrays using the insert method
        for p in pairs:
            self.insert(p.key, p.data)        
         
        
