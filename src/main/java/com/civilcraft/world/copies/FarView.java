package com.civilcraft.world.copies;

import com.civilcraft.core.config.Config;
import java.util.HashSet;
import java.util.Set;
import net.fabricmc.fabric.api.entity.event.v1.ServerEntityLevelChangeEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.minecraft.network.protocol.game.ClientboundSetChunkCacheRadiusPacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;

/**
 * Lets people see further in the great copies than the server shows elsewhere. An arena a thousand blocks across or a rocket two
 * hundred and forty high is a wall in the fog at the usual ten chunks. A client only takes ground as far out as it was told to expect,
 * so it is told on the way in and told again on the way out.
 */
public final class FarView {
	private static final Set<ResourceKey<Level>> FAR = new HashSet<>();
	/** How far apart the directions are that are looked along for land. */
	private static final double FAN = 0.12;

	private FarView() {
	}

	static void init() {
		ServerEntityLevelChangeEvents.AFTER_PLAYER_CHANGE_LEVEL.register((player, from, to) -> {
			if (FAR.contains(from.dimension()) != FAR.contains(to.dimension())) {
				tell(player, to);
			}
		});
		ServerPlayerEvents.JOIN.register(player -> {
			if (FAR.contains(player.level().dimension())) {
				tell(player, player.level());
			}
		});
	}

	/** Called when a copy with a great piece in it opens. */
	static void widen(ServerLevel level) {
		if (Config.get().greatCopyChunks > level.getServer().getPlayerList().getViewDistance()) {
			FAR.add(level.dimension());
			level.getChunkSource().setViewDistance(chunks(level));
		}
	}

	/**
	 * How many blocks of land lie before somebody without a gap, in every direction from {@code low} to {@code high}, both as angles from
	 * east to south. What is drawn in place of land that is too far off has to begin there. Right after somebody came, and when they fly
	 * fast, that is much nearer than what they will be sent in the end.
	 */
	public static double sent(ServerPlayer player, double low, double high) {
		ServerLevel level = player.level();
		ChunkMap map = level.getChunkSource().chunkMap;
		double far = Math.min(chunks(level), Math.max(2, player.requestedViewDistance())) * 16;
		int ways = Math.max(2, (int) Math.ceil((high - low) / FAN));
		for (int i = 0; i <= ways; i++) {
			double way = low + (high - low) * i / ways, x = Math.cos(way), z = Math.sin(way);
			for (double out = 8; out < far; out += 12) {
				int cx = (int) Math.floor(player.getX() + x * out) >> 4, cz = (int) Math.floor(player.getZ() + z * out) >> 4;
				if (!map.isChunkTracked(player, cx, cz) || map.getChunkToSend(ChunkPos.pack(cx, cz)) == null) {
					far = out;
				}
			}
		}
		return far;
	}

	private static int chunks(ServerLevel level) {
		int usual = level.getServer().getPlayerList().getViewDistance();
		return FAR.contains(level.dimension()) ? Math.max(usual, Math.min(32, Config.get().greatCopyChunks)) : usual;
	}

	private static void tell(ServerPlayer player, ServerLevel level) {
		player.connection.send(new ClientboundSetChunkCacheRadiusPacket(chunks(level)));
	}
}
