package com.tradedataagent.backend.task;

import org.springframework.stereotype.Service;

import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.NoSuchElementException;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class TaskService {
    private final Map<String, TaskEntity> tasks = new ConcurrentHashMap<>();

    public TaskResponse create(CreateTaskRequest request) {
        String taskId = UUID.randomUUID().toString();
        TaskEntity task = new TaskEntity(
                taskId,
                request.domain(),
                request.question(),
                request.taskType()
        );
        tasks.put(taskId, task);
        task.mark(TaskStatus.QUEUED);
        TaskResponse response = task.toResponse();
        simulateAgentDispatch(task);
        return response;
    }

    public TaskResponse get(String taskId) {
        TaskEntity task = tasks.get(taskId);
        if (task == null) {
            throw new NoSuchElementException("Task not found: " + taskId);
        }
        return task.toResponse();
    }

    public List<TaskResponse> list() {
        return tasks.values().stream()
                .map(TaskEntity::toResponse)
                .sorted(Comparator.comparing(TaskResponse::createdAt).reversed())
                .toList();
    }

    private void simulateAgentDispatch(TaskEntity task) {
        CompletableFuture.runAsync(() -> {
            try {
                task.mark(TaskStatus.RUNNING);
                Thread.sleep(800);
                task.succeed(Map.of(
                        "summary", "Agent task accepted by backend skeleton.",
                        "signals", List.of(),
                        "risks", List.of(Map.of(
                                "level", "low",
                                "message", "This is a scaffold result. Wire Redis/MQ and Python Worker next."
                        )),
                        "suggestions", List.of("Connect task dispatch to Redis Stream or MQ."),
                        "raw_report_markdown", "## Scaffold Result\n\nThe architecture path is ready."
                ));
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
                task.fail("Task execution interrupted.");
            } catch (RuntimeException ex) {
                task.fail(ex.getMessage());
            }
        });
    }
}
