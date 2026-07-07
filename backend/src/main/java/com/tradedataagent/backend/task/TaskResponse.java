package com.tradedataagent.backend.task;

import java.time.Instant;
import java.util.Map;

public record TaskResponse(
        String taskId,
        String domain,
        String question,
        String taskType,
        TaskStatus status,
        Map<String, Object> result,
        String errorMessage,
        Instant createdAt,
        Instant updatedAt
) {
}
