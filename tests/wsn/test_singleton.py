# Standard Library
import time

# Requirements
import pytest

# Celery
from celery_singleton import DuplicateTaskError, Singleton

# Project
from wsn import tasks


def test_archive_duplicate_lock(celery_session_app, celery_session_worker,
                                singleton_backend):
    envelop = {'payload': [], 'received': int(time.time())}
    tasks.archive.delay('meshlium', envelop)

    # The lock is released once the task has run
    lock = tasks.archive.generate_lock(tasks.archive.name, ('meshlium', envelop), {})
    assert singleton_backend.get(lock) is None

    # Simulate another worker already running archive('meshlium')
    assert singleton_backend.lock(lock, 'another-task-id') is True
    try:
        with pytest.raises(DuplicateTaskError):
            tasks.archive.delay('meshlium', envelop)

        # A different entry point is not a duplicate
        tasks.archive.delay('iridium', envelop)
    finally:
        singleton_backend.unlock(lock)


def test_singleton_retry_hands_over_lock(celery_session_app, celery_session_worker,
                                         singleton_backend):
    """
    A task that re-queues itself must not be treated as a duplicate of
    itself. This is what self.retry() does in production; with eager mode we
    call apply_async() directly because retry() does not re-queue.
    """
    runs = []

    @celery_session_app.task(base=Singleton, bind=True, unique_on=['n'],
                             raise_on_duplicate=True)
    def requeue_itself(self, n):
        runs.append(n)
        if len(runs) == 1:
            # Re-queue under the same task id, as self.retry() does. With
            # eager mode the re-queued run executes right away.
            self.apply_async(args=self.request.args, task_id=self.request.id)
            # A run may re-queue itself at most once, this is a no-op
            self.apply_async(args=self.request.args, task_id=self.request.id)
        return n

    requeue_itself.delay(7)

    # The original run plus the re-queued one
    assert runs == [7, 7]

    # The lock is released once the retried run has finished
    lock = requeue_itself.generate_lock(requeue_itself.name, (7,), {})
    assert singleton_backend.get(lock) is None
