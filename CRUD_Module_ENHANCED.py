from pymongo import MongoClient 
from bson.objectid import ObjectId 

class AnimalShelter(object): 
    # MongoClient initialization
    def __init__(self, USER, PASS): 
        # CONNECTION VARIABLES - hardcoded database, collection, and user
        USER = 'aacuser' 
        PASS = 'password123' 
        HOST = 'localhost' 
        PORT = 27017 
        DB = 'aac' 
        COL = 'animals' 

        # INITIALIZE CONNECTION
        self.client = MongoClient('mongodb://%s:%s@%s:%d' % (USER,PASS,HOST,PORT)) 
        self.database = self.client['%s' % (DB)] 
        self.collection = self.database['%s' % (COL)] 
            
          
    # CREATE DOCUMENT(S)
    def create(self, data):
        if data is not None: 
            insertValid = self.database.animals.insert_one(data)  # data should be dictionary

            # Return True if operation is successful, False if unsuccessful
            return True if insertValid.acknowledged else False

        else: 
            raise Exception("Nothing to save, because data parameter is empty") 

    # READ DOCUMENT(S)
    def read(self, data):
      if data is not None:
        result = self.database.animals.find(data, {'_id' : 0})

      else:
        result = self.database.animals.find({},{'_id' : 0})
    
      return result


    # UPDATE DOCUMENT(S)
    def update(self, data, operation):
      if data is not None:

        if self.database.animals.count_documents(data, limit = 1) != 0:
          result = self.database.animals.update_many(data, { '$set' : operation })
          return_val = result.modified_count
        
        else:
          return_val = "Nothing was updated"

        return return_val

      else:
        raise Exception("Nothing to update, because query is empty")


    # DELETE DOCUMENT(S)
    def delete(self, data):
      if data is not None:

        if self.database.animals.count_documents(data, limit = 1) != 0:
          result = self.database.animals.delete_many(data)
          return_val = result.deleted_count
        
        else:
          return_val = "Nothing was deleted"

        return return_val
      
      else:
        raise Exception("Nothing to delete, because query is empty")
