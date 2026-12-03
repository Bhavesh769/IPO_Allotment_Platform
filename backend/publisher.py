import os
import json
import pika

from dotenv import load_dotenv

load_dotenv()

credentials = pika.PlainCredentials(
    os.environ["RABBITMQ_USER"],
    os.environ["RABBITMQ_PASSWORD"]
)

connection = pika.BlockingConnection(
    pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "localhost"),
        port=int(os.getenv("RABBITMQ_PORT", "5672")),
        credentials=credentials
    )
)

channel = connection.channel()

channel.queue_declare(
    queue="test_queue",
    durable=True
)

message = {
    "event": "IPO_ALLOTMENT_REQUESTED",
    "ipo_id": 1
}

channel.basic_publish(
    exchange="",
    routing_key="test_queue",
    body=json.dumps(message),
    properties=pika.BasicProperties(delivery_mode=2)
)

print("Message published:", message)

connection.close()
