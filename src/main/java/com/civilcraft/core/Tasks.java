package com.civilcraft.core;

import com.civilcraft.CivilCraft;
import java.util.ArrayList;
import java.util.List;
import java.util.PriorityQueue;
import java.util.function.BooleanSupplier;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.server.MinecraftServer;

/** Server-thread scheduler driven by the end of every server tick. Only call it from the server thread. */
public final class Tasks {
	public interface Handle {
		void cancel();
	}

	private static final class Entry implements Handle, Comparable<Entry> {
		final Runnable action;
		final String system;
		final int period;
		final long order;
		long due;
		boolean cancelled;

		Entry(Runnable action, long due, int period, long order) {
			this.action = action;
			this.system = Breaker.systemOf(action.getClass());
			this.due = due;
			this.period = period;
			this.order = order;
		}

		@Override
		public void cancel() {
			cancelled = true;
		}

		@Override
		public int compareTo(Entry other) {
			int byTime = Long.compare(due, other.due);
			return byTime != 0 ? byTime : Long.compare(order, other.order);
		}
	}

	private static final PriorityQueue<Entry> QUEUE = new PriorityQueue<>();
	/** Repeating tasks set up while the mod loads, before there is a server. They belong to every world opened after that, not only to the first. */
	private static final List<Entry> LASTING = new ArrayList<>();
	/** What asks for the server to stay awake, see {@link #mustEnd}. */
	private static final List<BooleanSupplier> PRESSING = new ArrayList<>();
	private static volatile MinecraftServer server;
	private static long tick;
	private static long created;

	private Tasks() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTING.register(started -> {
			server = started;
			begin();
		});
		ServerTickEvents.END_SERVER_TICK.register(ticking -> advance());
		ServerLifecycleEvents.SERVER_STOPPED.register(stopped -> {
			server = null;
			clear();
		});
	}

	public static MinecraftServer server() {
		if (server == null) {
			throw new IllegalStateException("No server is running");
		}
		return server;
	}

	/**
	 * Runs on the server thread what another thread has made ready. A server that is stopping would let that other thread loose
	 * among its worlds while they are being saved, so whatever comes too late is left undone.
	 */
	public static void hand(Runnable action) {
		MinecraftServer running = server;
		if (running != null) {
			running.execute(() -> {
				if (running.isSameThread()) {
					action.run();
				}
			});
		}
	}

	public static long tick() {
		return tick;
	}

	/**
	 * An empty server goes to sleep after a minute, and whatever was half done waits for the next person to join. As long as
	 * {@code busy} says yes it stays awake. Asked every tick while nobody is on, so it has to be a cheap question.
	 */
	public static void mustEnd(BooleanSupplier busy) {
		PRESSING.add(busy);
	}

	/** Whether something is going on that has to end even with nobody on. */
	public static boolean pressing() {
		for (BooleanSupplier busy : PRESSING) {
			if (busy.getAsBoolean()) {
				return true;
			}
		}
		return false;
	}

	public static Handle later(int ticks, Runnable action) {
		Entry entry = new Entry(action, tick + Math.max(1, ticks), 0, created++);
		QUEUE.add(entry);
		return entry;
	}

	public static Handle every(int periodTicks, Runnable action) {
		int period = Math.max(1, periodTicks);
		// Phase-stagger periodic tasks on live servers so 50+ listeners never fire in one thundering-herd spike.
		long stagger = (server != null && period >= 10) ? Math.floorMod(created * 7L, period) : 0;
		Entry entry = new Entry(action, tick + period + stagger, period, created++);
		QUEUE.add(entry);
		if (server == null) {
			LASTING.add(entry);
		}
		return entry;
	}

	/** The clock starts at nothing for each world, and what was set up while the mod loaded starts again with it. */
	static void begin() {
		tick = 0;
		QUEUE.removeAll(LASTING);
		LASTING.removeIf(entry -> entry.cancelled);
		for (Entry entry : LASTING) {
			entry.due = entry.period + (entry.period >= 10 ? Math.floorMod(entry.order * 7L, entry.period) : 0);
			QUEUE.add(entry);
		}
	}

	static void clear() {
		QUEUE.clear();
		Breaker.clear();
	}

	static void advance() {
		tick++;
		// Polled before running so a task may schedule or cancel others while it runs.
		while (!QUEUE.isEmpty() && QUEUE.peek().due <= tick) {
			Entry entry = QUEUE.poll();
			if (entry.cancelled) {
				continue;
			}
			if (entry.period > 0 && Breaker.isTripped(entry.system)) {
				entry.due = tick + entry.period;
				QUEUE.add(entry);
				continue;
			}
			try {
				entry.action.run();
			} catch (Throwable t) {
				switch (Breaker.failed(entry.system, tick)) {
					case FIRST -> CivilCraft.LOGGER.error("Scheduled task of {} failed", entry.system, t);
					case AGAIN -> CivilCraft.LOGGER.warn("Scheduled task of {} failed again: {}", entry.system, t.toString());
					case TRIPPED -> {
						CivilCraft.LOGGER.error("{} failed {} times in a minute and is paused. Last failure:", entry.system, Breaker.LIMIT, t);
						Breaker.announce(entry.system);
					}
				}
			}
			if (entry.period > 0 && !entry.cancelled) {
				entry.due = tick + entry.period;
				QUEUE.add(entry);
			}
		}
	}
}
