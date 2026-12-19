from pymongo import MongoClient 
from bson.objectid import ObjectId 

class AnimalShelter(object): 
    """ CRUD operations for Animal collection in MongoDB """ 

    def __init__(self, USER, PASS): 
        # Initializing the MongoClient. This helps to access the MongoDB 
        # databases and collections. This is hard-wired to use the aac 
        # database, the animals collection, and the aac user. 
        # 
        # Connection Variables 
        # 
        USER = 'aacuser' 
        PASS = 'password123' 
        HOST = 'localhost' 
        PORT = 27017 
        DB = 'aac' 
        COL = 'animals' 
        # 
        # Initialize Connection 
        # 
        self.client = MongoClient('mongodb://%s:%s@%s:%d' % (USER,PASS,HOST,PORT)) 
        self.database = self.client['%s' % (DB)] 
        self.collection = self.database['%s' % (COL)] 
            
          
    # CREATE DOCUMENT(S)
    def create(self, data):
        if data is not None: 
            insertValid = self.database.animals.insert_one(data)  # data should be dictionary

            # Return True if operation is successful, False if not
            return True if insertValid.acknowledged else False

        else: 
            raise Exception("Nothing to save, because data parameter is empty") 

    # READ DOCUMENT(S)
    # Module 6 tutorial note: "class read method must support return of list object"
    def read(self, data):
      if data is not None:
        result = self.database.animals.find(data, {'_id' : 0})

        #for document in result:
        #  print(document)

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
