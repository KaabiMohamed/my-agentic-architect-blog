package io.github.kaabimohamed.oteldemo;

import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Profile;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

/**
 * pricing-service simulé : latence variable, quelques réponses lentes, des prix qui changent
 * et des pannes, pour que les traces racontent quelque chose.
 */
@RestController
@Profile("pricing")
class PricingController {

    private static final Logger log = LoggerFactory.getLogger(PricingController.class);

    @GetMapping("/prices/{offerId}")
    ResponseEntity<Map<String, Object>> price(@PathVariable String offerId) throws InterruptedException {
        var random = ThreadLocalRandom.current();
        double roll = random.nextDouble();
        Thread.sleep(roll < 0.05 ? 2500 : random.nextInt(40, 250));   // 5 % de réponses lentes
        if (roll > 0.95) {                                             // 5 % de pannes
            log.error("Fournisseur tarifaire indisponible pour l'offre {}", offerId);
            return ResponseEntity.status(503).build();
        }
        int price = roll > 0.85 ? 452 : 420;                           // 10 % de prix modifiés
        return ResponseEntity.ok(Map.of("offerId", offerId, "price", price));
    }
}
