package com.civilcraft.items.ability;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Tasks;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import org.jspecify.annotations.Nullable;

/**
 * Something a thing in the hand does for longer than a moment. It takes a step every tick until it says it is done. It is cut short when its
 * owner leaves, dies or changes worlds and when the server stops, so nothing it made is ever left behind.
 *
 * <p>Steps run at the start of the server's tick. What they move is then sent to the players in the same tick as the displays that
 * {@code Scene} moves at its end, so a rider and the car under them stay together.
 */
public abstract class Act {
	private static final List<Act> RUNNING = new ArrayList<>();
	private static boolean ready;

	public final ServerPlayer owner;
	public final ServerLevel level;
	private int age;
	private boolean over;

	protected Act(ServerPlayer owner) {
		this.owner = owner;
		this.level = owner.level();
	}

	public static void listen() {
		if (ready) {
			return;
		}
		ready = true;
		ServerTickEvents.START_SERVER_TICK.register(server -> tick());
		// Before the player is saved, so that nobody is saved in a seat.
		ServerPlayConnectionEvents.DISCONNECT.register((handler, server) -> cut(handler.player));
		ServerLifecycleEvents.SERVER_STOPPING.register(server -> {
			for (Act act : List.copyOf(RUNNING)) {
				act.finish(true);
			}
		});
	}

	/** One tick, {@code age} counting from 0. Returns false when it is done. */
	protected abstract boolean step(int age);

	/** Clears up. {@code cut} says that it was ended from outside and nobody is there to watch. */
	protected abstract void end(boolean cut);

	/** The first step runs with the next tick. */
	public final void begin() {
		RUNNING.add(this);
	}

	public final void finish(boolean cut) {
		if (over) {
			return;
		}
		over = true;
		RUNNING.remove(this);
		try {
			end(cut);
		} catch (RuntimeException e) {
			CivilCraft.LOGGER.error("{} did not end cleanly", getClass().getSimpleName(), e);
		}
	}

	public final boolean isOver() {
		return over;
	}

	public final int age() {
		return age;
	}

	/** Whether its owner can no longer be reached where it runs. */
	private boolean abandoned() {
		return owner.isRemoved() || owner.hasDisconnected() || !owner.isAlive() || owner.level() != level;
	}

	private static void tick() {
		if (RUNNING.isEmpty() || Tasks.server() == null) {
			return;
		}
		for (Act act : List.copyOf(RUNNING)) {
			if (act.over) {
				continue;
			}
			if (act.abandoned()) {
				act.finish(true);
				continue;
			}
			boolean goesOn;
			try {
				goesOn = act.step(act.age++);
			} catch (RuntimeException e) {
				CivilCraft.LOGGER.error("{} failed and was stopped", act.getClass().getSimpleName(), e);
				goesOn = false;
			}
			if (!goesOn) {
				act.finish(false);
			}
		}
	}

	private static void cut(ServerPlayer player) {
		for (Act act : List.copyOf(RUNNING)) {
			if (act.owner == player) {
				act.finish(true);
			} else {
				act.left(player);
			}
		}
	}

	/** Somebody else left the server while this was running. */
	protected void left(ServerPlayer player) {
	}

	/** The one of this kind that a player has running, or null. */
	public static <T extends Act> @Nullable T of(ServerPlayer owner, Class<T> kind) {
		for (Act act : RUNNING) {
			if (act.owner == owner && !act.over && kind.isInstance(act)) {
				return kind.cast(act);
			}
		}
		return null;
	}

	/** Every running one of a kind. */
	public static <T extends Act> List<T> all(Class<T> kind) {
		List<T> out = new ArrayList<>();
		for (Act act : RUNNING) {
			if (!act.over && kind.isInstance(act)) {
				out.add(kind.cast(act));
			}
		}
		return out;
	}
}
