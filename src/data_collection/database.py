from abc import abstractmethod, ABC
import itertools
import dotenv
from pinecone import Pinecone
import os
import asyncio
import time


from utils.helpers import chunks

class Database(ABC):
    _instance = None  # class-level singleton

    @abstractmethod
    async def connect(self):
        """Establish a connection to the database."""
        pass

    @abstractmethod
    async def upload_text_data(self, chunked_data, batch_size):
        """Upload chunked data to the database."""
        pass
    
    @abstractmethod
    async def search_database(self, query):
        pass

    @classmethod
    async def get_database(cls, db_type: str) -> 'Database':
        """
        Returns a singleton instance of the database.
        Connects it if it hasn't been connected yet.
        """
        if cls._instance:
            return cls._instance

        match db_type:
            case "pinecone":
                db_instance = PineconeDatabase()
                await db_instance.connect()
            case _:
                raise ValueError(f"Unknown database type: {db_type}")

        cls._instance = db_instance
        return cls._instance



class PineconeDatabase(Database):
    def __init__(self):
        self.client = None
        self.index = None

    async def connect(self):
        """Connect to Pinecone and create the index if it doesn't exist."""
        self.client = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
        index_name = os.environ["PINECONE_INDEX_NAME"]

        if not self.client.has_index(index_name):
            self.client.create_index_for_model(
                name=index_name,
                cloud="aws",
                region="us-east-1",
                embed={"model": "llama-text-embed-v2", "field_map": {"text": "chunk_text"}},
            )

        self.index = self.client.Index(host=os.environ["PINECONE_INDEX_HOST"])

    async def upload_text_data(self, chunked_data, batch_size=96):
      def chunks(iterable, size):
          it = iter(iterable)
          chunk = tuple(itertools.islice(it, size))
          while chunk:
              yield chunk
              chunk = tuple(itertools.islice(it, size))

      for batch in chunks(chunked_data, batch_size):
          # convert batch items to Pinecone format
          self.index.upsert_records(os.environ["PINECONE_INDEX_NAME"], batch)
          # time.sleep(1)
        
    async def search_database(self, query):
        # search the dense index
        results = self.index.search(
            namespace="rag-app",
            query={
                "top_k": 10,
                "inputs": {
                    'text': query
                }
            }
        )

        # print(results)

        # Print the results
        # for hit in results['result']['hits']:
        #     print(f"id: {hit['_id']:<5} | score: {round(hit['_score'], 2):<5} | text: {hit['fields']['chunk_text']:<50}")

        return results['result']['hits']

      # await asyncio.to_thread(self.index.upsert_records, records=records, namespace="__default__")          
