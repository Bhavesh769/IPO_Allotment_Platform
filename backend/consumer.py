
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

channel.basic_qos(prefetch_count=1)


def process_message(ch, method, properties, body):
    try:
        message = json.loads(body)
        print("Received message:", message)

        # Simulate successful processing
        print("Processing completed")

        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as exc:
        print("Processing failed:", exc)
        ch.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=True
        )


channel.basic_consume(
    queue="test_queue",
    on_message_callback=process_message,
    auto_ack=False
)

print("Waiting for messages. Press Ctrl+C to stop.")

try:
    channel.start_consuming()
except KeyboardInterrupt:
    channel.stop_consuming()
finally:
    connection.close()
