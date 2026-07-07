package com.tradedataagent.backend.task;

import java.time.Instant;
import java.util.Map;

class TaskEntity {
    private final String taskId;
    private final String domain;
    private final String question;
    private final String taskType;
    private final Instant createdAt;
    private TaskStatus status;
    private Map<String, Object> result;
    private String errorMessage;
    private Instant updatedAt;

    TaskEntity(String taskId, String domain, String question, String taskType) {
        this.taskId = taskId;
        this.domain = domain;
        this.question = question;
        this.taskType = taskType == null || taskType.isBlank() ? "market_analysis" : taskType;
        this.status = TaskStatus.CREATED;
        this.createdAt = Instant.now();
        this.updatedAt = this.createdAt;
    }

    String taskId() {
        return taskId;
    }

    void mark(TaskStatus status) {
        this.status = status;
        this.updatedAt = Instant.now();
    }

    void succeed(Map<String, Object> result) {
        this.result = result;
        mark(TaskStatus.SUCCESS);
    }

    void fail(String errorMessage) {
        this.errorMessage = errorMessage;
        mark(TaskStatus.FAILED);
    }

    TaskResponse toResponse() {
        return new TaskResponse(
                taskId,
                domain,
                question,
                taskType,
                status,
                result,
                errorMessage,
                createdAt,
                updatedAt
        );
    }
}
