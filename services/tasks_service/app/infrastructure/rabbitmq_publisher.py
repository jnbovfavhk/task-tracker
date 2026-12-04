import pika
import logging
import os

logger = logging.getLogger(__name__)

QUEUE_NAME = os.getenv("RABBITMQ_QUEUE", "task_events")


def publish_to_rabbitmq(event_type: str, message: str):
    """Публикует событие в RabbitMQ"""
    rabbit_url = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/%2F")

    try:
        connection = pika.BlockingConnection(pika.URLParameters(rabbit_url))
        channel = connection.channel()

        channel.queue_declare(queue=QUEUE_NAME, durable=True)

        channel.basic_publish(
            exchange='',
            routing_key=QUEUE_NAME,
            body=message,
            properties=pika.BasicProperties(
                delivery_mode=2,
                headers={'event_type': event_type},
                content_type='application/json',
            )
        )
        logger.info("Сообщение опубликовано в RabbitMQ (queue: %s, event_type: %s)", QUEUE_NAME, event_type)

        connection.close()
    except Exception as e:
        logger.error("Ошибка публикации в RabbitMQ: %s", e)
        raise