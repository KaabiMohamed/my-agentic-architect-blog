package io.github.kaabimohamed.travelmcp.adapter.in.mcp;

import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import io.github.kaabimohamed.travelmcp.domain.ToolException;
import io.modelcontextprotocol.spec.McpSchema.CallToolResult;

import java.util.function.Supplier;

/**
 * Traduit les résultats et les erreurs du cœur applicatif en résultats MCP.
 * Une erreur métier devient un résultat {@code isError: true} lisible par le modèle (et non une erreur JSON-RPC) :
 * {@code {"error": {"code", "retryable", "hint", "detail"}}}.
 */
final class ToolResults {

    record ToolError(String code, boolean retryable, String hint, String detail) {
    }

    record ErrorEnvelope(ToolError error) {
    }

    private static final ObjectMapper JSON = new ObjectMapper()
            .registerModule(new JavaTimeModule())
            .disable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS)
            .setSerializationInclusion(JsonInclude.Include.NON_NULL);

    private ToolResults() {
    }

    static CallToolResult run(Supplier<?> call) {
        try {
            return CallToolResult.builder().addTextContent(write(call.get())).isError(false).build();
        } catch (ToolException e) {
            ToolError error = new ToolError(e.code().name(), e.code().retryable(), e.code().hint(), e.getMessage());
            return CallToolResult.builder().addTextContent(write(new ErrorEnvelope(error))).isError(true).build();
        }
    }

    private static String write(Object value) {
        try {
            return JSON.writeValueAsString(value);
        } catch (JsonProcessingException e) {
            throw new IllegalStateException("Sérialisation impossible", e);
        }
    }
}
