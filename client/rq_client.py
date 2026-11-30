from redis import Redis
from rq import Queue,SimpleWorker

redis_connection=Redis(
    host="localhost",
    port="6379",
    db=0
)

queue=Queue('rag-queue',connection=redis_connection)

if __name__ == "__main__":
    worker = SimpleWorker([queue], connection=redis_connection)
    worker.work()