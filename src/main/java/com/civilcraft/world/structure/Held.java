package com.civilcraft.world.structure;

import com.civilcraft.core.Tasks;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.ChunkPos;

/**
 * Keeps land loaded that nobody stands on, so that something large can go up there before anybody sees it. Land that was never made is
 * made in the background. It stays for as long as somebody goes on asking for it.
 */
public final class Held {
	/** How far past the edge of something a player can be when its land is asked for: further than anybody sees. */
	public static final int AHEAD = 230;
	/** Ticks between two renewals. The ticket itself lasts twice as long. */
	private static final int STEP = 10;

	private record Land(ServerLevel level, ChunkPos middle, int radius) {
	}

	private static final Map<Land, Long> UNTIL = new HashMap<>();

	private Held() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(STEP, Held::renew));
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> UNTIL.clear());
	}

	/** Asks for everything within {@code reach} blocks of a spot for this many ticks and says whether all of it is there by now. */
	public static boolean ask(ServerLevel level, int x, int z, int reach, int ticks) {
		Land land = new Land(level, new ChunkPos(x >> 4, z >> 4), reach / 16 + 1);
		if (UNTIL.put(land, Tasks.tick() + ticks) == null) {
			level.getChunkSource().addTicketAndLoadWithRadius(TicketType.PLAYER_SPAWN, land.middle, land.radius);
		}
		return loaded(level, x, z, reach);
	}

	public static boolean loaded(ServerLevel level, int x, int z, int reach) {
		for (int cx = (x - reach) >> 4; cx <= (x + reach) >> 4; cx++) {
			for (int cz = (z - reach) >> 4; cz <= (z + reach) >> 4; cz++) {
				if (level.getChunkSource().getChunkNow(cx, cz) == null) {
					return false;
				}
			}
		}
		return true;
	}

	/** Whether one of these people is close enough to something this large that it should be put up. */
	public static boolean due(List<ServerPlayer> people, int x, int z, int reach) {
		for (ServerPlayer player : people) {
			if (Math.hypot(player.getX() - x, player.getZ() - z) < reach + AHEAD) {
				return true;
			}
		}
		return false;
	}

	private static void renew() {
		long now = Tasks.tick();
		UNTIL.values().removeIf(until -> until < now);
		UNTIL.keySet().forEach(land -> land.level.getChunkSource().addTicketWithRadius(TicketType.PLAYER_SPAWN, land.middle, land.radius));
	}
}
