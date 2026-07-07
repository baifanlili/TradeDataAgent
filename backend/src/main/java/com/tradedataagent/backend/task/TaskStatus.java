package com.tradedataagent.backend.task;

public enum TaskStatus {
    CREATED,
    QUEUED,
    RUNNING,
    SUCCESS,
    FAILED,
    TIMEOUT,
    CANCELED
}
