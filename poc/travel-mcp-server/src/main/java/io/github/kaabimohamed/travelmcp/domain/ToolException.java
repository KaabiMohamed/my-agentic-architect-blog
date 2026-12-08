package io.github.kaabimohamed.travelmcp.domain;

/**
 * Erreur métier typée. L'adaptateur MCP la transforme en résultat d'outil
 * {@code isError: true} avec {@code code}, {@code retryable} et {@code hint}.
 */
public class ToolException extends RuntimeException {

    private final ErrorCode code;

    public ToolException(ErrorCode code, String detail) {
        super(detail);
        this.code = code;
    }

    public ErrorCode code() {
        return code;
    }

    public static ToolException invalid(String detail) {
        return new ToolException(ErrorCode.INVALID_ARGUMENT, detail);
    }
}
