async fn supersede_other_pending_chunks_for_endpoint(
    state: &Arc<ServerState>,
    sandbox: &Sandbox,
    new_chunk_id: &str,
    host: &str,
    port: i32,
    binary: &str,
) {
    // Empty host/port/binary should not supersede anything — the matcher would
    // accidentally cover unrelated chunks. Defensive skip.
    if host.is_empty() || port == 0 || binary.is_empty() {
        return;
    }
    let sandbox_id = sandbox.object_id();

    let pending = match state
        .store
        .list_draft_chunks(sandbox_id, Some("pending"))
        .await
    {
        Ok(records) => records,
        Err(err) => {
            warn!(
                sandbox_id = %sandbox_id,
                error = %err,
                "supersede scan failed; older pending chunks (if any) remain pending"
            );
            return;
        }
    };

    let now_ms = current_time_ms();
    for other in pending {
        if other.id == new_chunk_id
            || other.host != host
            || other.port != port
            || other.binary != binary
        {
            continue;
        }

        let reason = format!("superseded by chunk {new_chunk_id}");
        match state
            .store
            .update_draft_chunk_status(&other.id, "rejected", Some(now_ms), Some(&reason))
            .await
        {
            Ok(_) => {
                info!(
                    sandbox_id = %sandbox_id,
                    superseded_chunk = %other.id,
                    by_chunk = %new_chunk_id,
                    host = %host,
                    port = port,
                    binary = %binary,
                    "Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary)"
                );
                emit_gateway_policy_reject_audit_log(sandbox, &other, &reason, AUTO_REJECT_ACTOR);
            }
            Err(err) => {
                warn!(
                    chunk_id = %other.id,
                    error = %err,
                    "supersede auto-reject failed; chunk remains pending"
                );
            }
        }
    }
}
