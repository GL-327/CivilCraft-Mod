package com.civilcraft.items.ability.campus;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.ability.finds.Finds;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

/** Night Slippers: whoever carries them makes no sound when they walk. Sculk does not hear them and what hunts by eye and ear notices them from half as far. */
public final class Slippers {
	/** How far something notices a player from, as a share of what it would. */
	public static final double SEEN = 0.5;
	/** How fast a copy notices somebody who only walks about in it, as a share of what it would. */
	public static final double NOTICED = 0.67;
	private static final int PERIOD = 10;
	/** Who carries them. Every creature that looks for somebody asks, so nobody's bag is gone through for each of them. */
	private static final Set<UUID> SOFT = new HashSet<>();

	private Slippers() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			SOFT.clear();
			Tasks.every(PERIOD, () -> look(server));
		});
	}

	static void look(MinecraftServer server) {
		SOFT.clear();
		for (ServerPlayer player : server.getPlayerList().getPlayers()) {
			if (Finds.carries(player, Campus.SLIPPERS)) {
				SOFT.add(player.getUUID());
			}
		}
	}

	public static boolean worn(Entity entity) {
		return !SOFT.isEmpty() && entity instanceof ServerPlayer && SOFT.contains(entity.getUUID());
	}
}
