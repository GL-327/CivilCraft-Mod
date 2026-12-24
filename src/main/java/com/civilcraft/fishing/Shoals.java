package com.civilcraft.fishing;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.minimap.Minimap;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.boss.EventSites;
import com.civilcraft.world.copies.Copies;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Marked spots of better fishing. They appear on open water near people, drift, thin out and go. A line in one bites faster,
 * rarer fish come more often and the catch runs a little larger. They show as bubbles on the water and as pins on the map.
 */
public final class Shoals {
	private static final int CHECK_TICKS = 20;
	private static final int SPAWN_EVERY = 30;
	private static final int TELL_COOLDOWN = 20 * 30;

	/** One shoal. {@code (dx, dz)} is the way it is drifting. */
	public static final class Shoal {
		final ServerLevel level;
		double x;
		double y;
		double z;
		double dx;
		double dz;
		final long expires;

		Shoal(ServerLevel level, double x, double y, double z, double dx, double dz, long expires) {
			this.level = level;
			this.x = x;
			this.y = y;
			this.z = z;
			this.dx = dx;
			this.dz = dz;
			this.expires = expires;
		}

		long left() {
			return expires - Tasks.tick();
		}
	}

	private static final List<Shoal> ACTIVE = new ArrayList<>();
	private static final java.util.Map<java.util.UUID, Long> TOLD = new java.util.HashMap<>();
	private static int clock;

	private Shoals() {
	}

	public static void init() {
		Minimap.addMarkers(() -> ACTIVE.stream().filter(s -> s.level.dimension() == Level.OVERWORLD)
			.map(s -> new Minimap.Marker(s.x, s.z, "Shoal")).toList());
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			ACTIVE.clear();
			TOLD.clear();
			Tasks.every(CHECK_TICKS, () -> tick(server.getPlayerList().getPlayers()));
		});
	}

	/** The shoal a bobber floats in, or null. */
	public static @Nullable Shoal at(ServerLevel level, Vec3 pos) {
		for (Shoal shoal : ACTIVE) {
			if (shoal.level == level && ShoalRules.inside(pos.x - shoal.x, pos.y - shoal.y, pos.z - shoal.z)) {
				return shoal;
			}
		}
		return null;
	}

	public static double speedBonus(Shoal shoal) {
		return ShoalRules.speedBonus(shoal.left());
	}

	public static double sizeBonus(@Nullable Shoal shoal) {
		return shoal == null ? 0 : ShoalRules.sizeBonus(shoal.left());
	}

	/** Tells an angler once in a while that the water under the bobber is thick with fish. */
	public static void tell(ServerPlayer player) {
		long now = Tasks.tick();
		Long last = TOLD.get(player.getUUID());
		if (last == null || now - last > TELL_COOLDOWN) {
			TOLD.put(player.getUUID(), now);
			Txt.actionBar(player, "&bThe water here is thick with fish.");
		}
	}

	private static void tick(List<ServerPlayer> players) {
		clock += CHECK_TICKS;
		ACTIVE.removeIf(shoal -> shoal.left() <= 0);
		for (Shoal shoal : ACTIVE) {
			drift(shoal);
			show(shoal);
		}
		if (clock % (SPAWN_EVERY * 20) != 0) {
			return;
		}
		for (ServerPlayer player : players) {
			ServerLevel level = player.level();
			if (level.dimension() != Level.OVERWORLD || Copies.of(level) != null) {
				continue;
			}
			int nearby = 0;
			for (Shoal shoal : ACTIVE) {
				nearby += shoal.level == level && Math.hypot(shoal.x - player.getX(), shoal.z - player.getZ()) < ShoalRules.NEAR ? 1 : 0;
			}
			if (ShoalRules.mayAppear(nearby, player.getRandom().nextDouble())) {
				appear(player, level);
			}
		}
	}

	private static void appear(ServerPlayer player, ServerLevel level) {
		var random = player.getRandom();
		for (int attempt = 0; attempt < 6; attempt++) {
			double angle = random.nextDouble() * Math.PI * 2;
			double distance = ShoalRules.SPAWN_MIN + random.nextDouble() * (ShoalRules.SPAWN_MAX - ShoalRules.SPAWN_MIN);
			int x = (int) Math.floor(player.getX() + Math.cos(angle) * distance);
			int z = (int) Math.floor(player.getZ() + Math.sin(angle) * distance);
			if (!level.hasChunk(x >> 4, z >> 4)) {
				continue;
			}
			int top = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z);
			if (deepWater(level, x, top - 1, z)) {
				double drift = random.nextDouble() * Math.PI * 2;
				ACTIVE.add(new Shoal(level, x + 0.5, top - 0.5, z + 0.5, Math.cos(drift) * ShoalRules.DRIFT, Math.sin(drift) * ShoalRules.DRIFT,
					Tasks.tick() + ShoalRules.lifetime(random.nextDouble())));
				return;
			}
		}
	}

	private static boolean deepWater(ServerLevel level, int x, int y, int z) {
		for (int i = 0; i < ShoalRules.MIN_WATER; i++) {
			if (!level.getFluidState(new BlockPos(x, y - i, z)).is(FluidTags.WATER)) {
				return false;
			}
		}
		return level.getFluidState(new BlockPos(x, y + 1, z)).isEmpty();
	}

	private static void drift(Shoal shoal) {
		double step = CHECK_TICKS / 20.0;
		double nx = shoal.x + shoal.dx * step;
		double nz = shoal.z + shoal.dz * step;
		int bx = (int) Math.floor(nx);
		int bz = (int) Math.floor(nz);
		if (shoal.level.hasChunk(bx >> 4, bz >> 4) && deepWater(shoal.level, bx, (int) Math.floor(shoal.y), bz)) {
			shoal.x = nx;
			shoal.z = nz;
		} else {
			shoal.dx = -shoal.dx;
			shoal.dz = -shoal.dz;
		}
	}

	private static void show(Shoal shoal) {
		double strength = ShoalRules.strength(shoal.left());
		int count = 3 + (int) Math.round(6 * strength);
		double spread = ShoalRules.RADIUS * 0.5;
		shoal.level.sendParticles(ParticleTypes.FISHING, shoal.x, shoal.y + 0.5, shoal.z, count, spread, 0.1, spread, 0.02);
		shoal.level.sendParticles(ParticleTypes.BUBBLE, shoal.x, shoal.y, shoal.z, count, spread, 0.3, spread, 0.02);
	}

	/** Sound the Deep: pings every shoal within reach and says where they lie. */
	public static boolean sound(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		List<Shoal> near = new ArrayList<>();
		for (Shoal shoal : ACTIVE) {
			if (shoal.level == level && Math.hypot(shoal.x - player.getX(), shoal.z - player.getZ()) <= SOUND_RANGE) {
				near.add(shoal);
			}
		}
		Sfx.play(level, player.position(), SoundEvents.SCULK_CLICKING, 1.2f, 0.6f);
		if (near.isEmpty()) {
			Txt.actionBar(player, "&7Nothing answers within " + (int) SOUND_RANGE + " blocks.");
			return true;
		}
		for (Shoal shoal : near) {
			Vec3 at = new Vec3(shoal.x, shoal.y, shoal.z);
			Fx.pillar(level, at, 14, 1.2, 0x4FD0E8, 200);
			double dx = shoal.x - player.getX();
			double dz = shoal.z - player.getZ();
			Txt.send(player, "&bShoal &f" + Math.round(Math.hypot(dx, dz)) + "m &7" + EventSites.compass(dx, dz));
		}
		return true;
	}

	/** How far the Fathom Rod hears. */
	public static final double SOUND_RANGE = 128;
}
