from backend.app.database import get_connection


def log_llm_call(
    request_id: str,
    model: str,
    prompt_version: str,
    latency_ms: float,
    input_tokens: int,
    output_tokens: int,
    estimated_cost_usd: float,
    status: str = "SUCCESS",
    error_message: str = None,
):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO telemetry_logs
        (request_id, model, prompt_version, latency_ms, input_tokens, output_tokens, estimated_cost_usd, status, error_message)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            request_id,
            model,
            prompt_version,
            latency_ms,
            input_tokens,
            output_tokens,
            estimated_cost_usd,
            status,
            error_message,
        ),
    )
    conn.commit()
    conn.close()


def get_telemetry_summary() -> dict:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            COUNT(*) as total_calls,
            COALESCE(ROUND(AVG(latency_ms), 2), 0) as avg_latency_ms,
            COALESCE(SUM(input_tokens + output_tokens), 0) as total_tokens,
            COALESCE(ROUND(SUM(estimated_cost_usd), 6), 0) as total_cost_usd,
            COALESCE(SUM(CASE WHEN status != 'SUCCESS' THEN 1 ELSE 0 END), 0) as error_count
        FROM telemetry_logs
    """)
    row = dict(cur.fetchone())
    conn.close()
    return row
