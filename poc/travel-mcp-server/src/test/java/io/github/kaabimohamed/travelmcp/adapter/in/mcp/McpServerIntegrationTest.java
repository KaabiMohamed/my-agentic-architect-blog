package io.github.kaabimohamed.travelmcp.adapter.in.mcp;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.github.kaabimohamed.travelmcp.adapter.out.memory.SimulatedApprovalService;
import io.github.kaabimohamed.travelmcp.adapter.out.memory.SimulatedOfferProvider;
import io.modelcontextprotocol.client.McpClient;
import io.modelcontextprotocol.client.McpSyncClient;
import io.modelcontextprotocol.client.transport.HttpClientStreamableHttpTransport;
import io.modelcontextprotocol.spec.McpSchema.CallToolRequest;
import io.modelcontextprotocol.spec.McpSchema.CallToolResult;
import io.modelcontextprotocol.spec.McpSchema.TextContent;
import io.modelcontextprotocol.spec.McpSchema.Tool;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;

import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Function;
import java.util.stream.Collectors;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Bout en bout : un vrai client MCP (SDK Java) parle au serveur en Streamable HTTP.
 * Vérifie le catalogue (noms, annotations, schéma) et le parcours complet search → reprice → create_booking.
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class McpServerIntegrationTest {

    private static final ObjectMapper JSON = new ObjectMapper();

    @LocalServerPort
    int port;

    @Autowired
    SimulatedApprovalService approvals;

    @Autowired
    SimulatedOfferProvider provider;

    private McpSyncClient client;

    @BeforeEach
    void connect() {
        var transport = HttpClientStreamableHttpTransport.builder("http://localhost:" + port).build();
        client = McpClient.sync(transport).requestTimeout(Duration.ofSeconds(10)).build();
        client.initialize();
    }

    @AfterEach
    void close() {
        client.closeGracefully();
    }

    @Test
    void le_catalogue_expose_les_trois_outils_avec_leurs_annotations() {
        Map<String, Tool> tools = client.listTools().tools().stream()
                .collect(Collectors.toMap(Tool::name, Function.identity()));

        assertThat(tools).containsOnlyKeys("search_offers", "reprice_offer", "create_booking");
        assertThat(tools.get("search_offers").annotations().readOnlyHint()).isTrue();
        assertThat(tools.get("reprice_offer").annotations().readOnlyHint()).isTrue();

        Tool booking = tools.get("create_booking");
        assertThat(booking.annotations().readOnlyHint()).isFalse();
        assertThat(booking.annotations().destructiveHint()).isTrue();
        assertThat(booking.annotations().idempotentHint()).isTrue();
        assertThat(booking.inputSchema().required())
                .contains("offerId", "expectedPrice", "passengerIds", "paymentMethodId", "idempotencyKey");
    }

    @Test
    void parcours_complet_avec_approval_hors_du_modele() throws Exception {
        JsonNode search = call("search_offers", Map.of(
                "origin", "CDG", "destination", "JFK", "departureDate", "2027-03-12", "passengers", 1));
        JsonNode offer = search.get("offers").get(0);
        String offerId = offer.get("offerId").asText();

        JsonNode reprice = call("reprice_offer", Map.of("offerId", offerId));
        assertThat(reprice.get("status").asText()).isEqualTo("CONFIRMED");

        String key = UUID.randomUUID().toString();
        Map<String, Object> booking = Map.of(
                "offerId", offerId,
                "expectedPrice", Map.of("amount", reprice.get("price").get("amount").decimalValue(),
                        "currency", reprice.get("price").get("currency").asText()),
                "passengerIds", List.of("pax_1"),
                "paymentMethodId", "pm_visa_1",
                "idempotencyKey", key);

        assertThat(call("create_booking", booking).get("status").asText()).isEqualTo("PENDING_APPROVAL");

        approvals.approve(key); // le voyageur répond dans son application, pas dans la conversation

        JsonNode confirmed = call("create_booking", booking);
        assertThat(confirmed.get("status").asText()).isEqualTo("CONFIRMED");
        assertThat(confirmed.get("pnr").asText()).hasSize(6);
    }

    @Test
    void une_erreur_metier_revient_en_isError_avec_code_retryable_et_hint() throws Exception {
        CallToolResult result = client.callTool(new CallToolRequest("reprice_offer", Map.of("offerId", "off_inconnue")));

        assertThat(result.isError()).isTrue();
        JsonNode error = JSON.readTree(text(result)).get("error");
        assertThat(error.get("code").asText()).isEqualTo("OFFER_NOT_FOUND");
        assertThat(error.get("retryable").asBoolean()).isFalse();
        assertThat(error.get("hint").asText()).contains("search_offers");
    }

    private JsonNode call(String tool, Map<String, Object> arguments) throws Exception {
        CallToolResult result = client.callTool(new CallToolRequest(tool, arguments));
        assertThat(result.isError()).as(text(result)).isFalse();
        return JSON.readTree(text(result));
    }

    private static String text(CallToolResult result) {
        return ((TextContent) result.content().get(0)).text();
    }
}
