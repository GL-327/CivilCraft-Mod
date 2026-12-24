package com.civilcraft.core;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.concurrent.CountDownLatch;
import net.minecraft.util.thread.ReentrantBlockableEventLoop;
import org.junit.jupiter.api.Test;

/**
 * A server that has stopped lets other threads run what they hand it themselves. If the server's own count of the tasks it is in
 * goes wrong through that, it believes for ever that it is in one and never gets past "Saving worlds".
 */
class TaskCountTest {
	private static final int MANY = 300_000;

	/** Runs everything on the thread that hands it over, as a stopped server does. */
	private static final class Stopped extends ReentrantBlockableEventLoop<Runnable> {
		private final Thread own = Thread.currentThread();

		Stopped() {
			super("stopped", false);
		}

		@Override
		protected boolean scheduleExecutables() {
			return false;
		}

		@Override
		public Runnable wrapRunnable(Runnable task) {
			return task;
		}

		@Override
		protected boolean shouldRun(Runnable task) {
			return true;
		}

		@Override
		protected Thread getRunningThread() {
			return own;
		}

		boolean busy() {
			return runningTask();
		}
	}

	@Test
	void whatAnotherThreadRunsIsNotCounted() throws InterruptedException {
		Stopped server = new Stopped();
		CountDownLatch inside = new CountDownLatch(1);
		CountDownLatch seen = new CountDownLatch(1);
		Thread other = new Thread(() -> server.execute(() -> {
			inside.countDown();
			try {
				seen.await();
			} catch (InterruptedException stopped) {
				Thread.currentThread().interrupt();
			}
		}));
		other.start();
		inside.await();
		boolean busy = server.busy();
		seen.countDown();
		other.join();
		assertFalse(busy, "the server thought it was in a task that another thread was running");
	}

	@Test
	void theCountIsNothingAgainAfterManyTasksOnTwoThreads() throws InterruptedException {
		Stopped server = new Stopped();
		Runnable many = () -> {
			for (int i = 0; i < MANY; i++) {
				server.execute(() -> { });
			}
		};
		Thread other = new Thread(many);
		other.start();
		many.run();
		other.join();
		assertFalse(server.busy(), "the server believes for ever that it is in a task");
	}

	@Test
	void itsOwnTasksStillCount() {
		Stopped server = new Stopped();
		boolean[] busy = {false};
		server.execute(() -> busy[0] = server.busy());
		assertTrue(busy[0]);
		assertFalse(server.busy());
	}
}
