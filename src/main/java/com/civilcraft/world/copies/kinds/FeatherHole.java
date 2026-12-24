package com.civilcraft.world.copies.kinds;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Acts;
import com.civilcraft.world.copies.piece.CrossingLand;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

/**
 * The thin point of E12, at the outer edge of the last turn: a hole in the drift, three times as tall as a gate and as narrow as a door, in the
 * shape one long feather would leave that was stood on its end there. There is a grey sea behind it and a hard wind comes through.
 */
final class FeatherHole {
	private static final Map<ServerLevel, FeatherHole> OF = new HashMap<>();
	private static final double NEAR = 130;
	/** How tall it is. Its two sides lie so far back in the model that half of their length is height, which is made up for here. */
	private static final float SIZE = 18;

	private final ServerLevel level;
	private final Vec3 foot;
	private final Scene scene;
	private long until;

	private FeatherHole(ServerLevel level, CrossingLand land) {
		this.level = level;
		this.foot = place(land);
		this.scene = Scene.at(level, foot).budget(SceneVfx.Kind.COSMETIC, 1);
		scene.add(Displays.viewRange(Displays.skyLit(Displays.item(ProcessionSight.stack("feather", 0xFFFFFF), Xf.at(0.53, 8.8, 0).rotY(90).scale(SIZE, 2 * SIZE, 0.04f))), 4));
		scene.start();
	}

	static void hook() {
		ServerTickEvents.END_SERVER_TICK.register(server -> {
			for (FeatherHole each : List.copyOf(OF.values())) {
				if (each.level.getGameTime() > each.until || each.scene.isEnded()) {
					OF.remove(each.level);
					each.scene.stop();
				} else {
					each.tick();
				}
			}
		});
	}

	static void forget() {
		OF.clear();
	}

	/** The middle of its foot. */
	static Vec3 place(CrossingLand land) {
		return new Vec3(land.x + CrossingLand.FEATHER_X + 0.5, CrossingLand.FEATHER, land.z + CrossingLand.FEATHER_Z + 0.5);
	}

	/** Called once a second for each person in the copy. */
	static void wake(ServerLevel level, CrossingLand land) {
		Vec3 at = place(land);
		if (level.players().stream().noneMatch(player -> player.position().distanceToSqr(at) < NEAR * NEAR)) {
			return;
		}
		OF.computeIfAbsent(level, l -> new FeatherHole(l, land)).until = level.getGameTime() + 45;
	}

	private void tick() {
		long time = level.getGameTime();
		if (time % 3 == 0) {
			// Spray and wind, flat along the ground and out over the road.
			double high = 1 + level.getRandom().nextDouble() * 15, wide = (level.getRandom().nextDouble() - 0.5) * 1.6;
			level.sendParticles(time % 9 == 0 ? ParticleTypes.SPLASH : ParticleTypes.SNOWFLAKE, foot.x + 0.8, foot.y + high, foot.z + wide, 0, 1, -0.05, 0.1, 0.55);
			level.sendParticles(ParticleTypes.WHITE_ASH, foot.x + 1.5, foot.y + high * 0.6, foot.z + wide * 2, 2, 0.4, 0.4, 0.4, 0.4);
		}
		if (time % 90 == 10) {
			Acts.sound(level, foot.add(0, 7, 0), "block.water.ambient", 3, 0.5);
			Acts.sound(level, foot.add(0, 7, 0), "entity.generic.splash", 1.2, 0.5);
		}
		if (time % 170 == 30) {
			for (ServerPlayer player : level.players()) {
				if (player.position().distanceToSqr(foot) < 40 * 40) {
					Acts.sound(level, foot.add(0, 7, 0), "item.elytra.flying", 0.7, 0.7);
					break;
				}
			}
		}
	}
}
