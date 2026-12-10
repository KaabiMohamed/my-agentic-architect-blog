package io.github.kaabimohamed.oteldemo;

import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/** notification-service : consomme booking.confirmed. Le contexte de trace arrive dans les headers. */
@Component
@Profile("notification")
class NotificationListener {

    private static final Logger log = LoggerFactory.getLogger(NotificationListener.class);

    @KafkaListener(topics = "booking.confirmed")
    void onBookingConfirmed(ConsumerRecord<String, String> record) throws InterruptedException {
        Thread.sleep(30);
        log.info("Notification envoyée au voyageur pour le PNR {}", record.key());
    }
}
