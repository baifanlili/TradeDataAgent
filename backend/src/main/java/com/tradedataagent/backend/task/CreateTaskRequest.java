package com.tradedataagent.backend.task;

import jakarta.validation.constraints.NotBlank;

public record CreateTaskRequest(
        @NotBlank String domain,
        @NotBlank String question,
        String taskType
) {
}
