package com.civilcraft.world.structure;

import com.civilcraft.core.Tasks;
import com.civilcraft.world.miscopy.Miscopies;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/**
 * What stands guard at a site. The first time a player comes within {@link #RANGE} blocks of the edge of a placed site its guards are
 * made, once, and the site is marked so they are not made again. A site somebody had already opened gets none.
 */
final class Guards {
	static final int RANGE = 24;
	private static final int PERIOD = 40;
	/** The room the largest of them needs, over its feet and from side to side. */
	private static final int TALL = 3;
	private static final double BROAD = 0.8;
	/** The kinds of {@link Miscopies}, by site. A site that is not listed has nobody on it. */
	private static final Map<String, String[]> POSTED = Map.ofEntries(
		on("survey_station", Miscopies.LEVELLER, Miscopies.LEVELLER, Miscopies.PLUMB),
		on("standing_well", Miscopies.TIDEWALKER, Miscopies.TIDEWALKER),
		on("bridge_over_nothing", Miscopies.TWO_SHADOW),
		on("inland_lighthouse", Miscopies.KEPT_LIGHT, Miscopies.KEPT_LIGHT),
		on("doubled_barn", Miscopies.STACKED, Miscopies.BELLWETHER),
		on("rebuild_floor", Miscopies.GREYBACK, Miscopies.GREYBACK),
		on("lab_city_office", Miscopies.KEPT_LIGHT, Miscopies.KEPT_LIGHT),
		on("lab_city_dormitory", Miscopies.TWO_SHADOW, Miscopies.KEPT_LIGHT),
		on("lab_city_canteen", Miscopies.STACKED, Miscopies.STACKED),
		on("lab_city_workshop", Miscopies.PLUMB, Miscopies.PLUMB),
		on("lab_city_store", Miscopies.STACKED, Miscopies.PLUMB),
		on("lab_city_generator", Miscopies.KEPT_LIGHT, Miscopies.LEVELLER),
		on("lab_city_yard", Miscopies.GREYBACK, Miscopies.GREYBACK),
		on("lab_city_greenhouse", Miscopies.TIDEWALKER, Miscopies.BELLWETHER),
		on("lab_city_clinic", Miscopies.TWO_SHADOW, Miscopies.TWO_SHADOW),
		on("lab_city_control", Miscopies.KEPT_LIGHT, Miscopies.TWO_SHADOW),
		on("lab_city_ringhall", Miscopies.TWO_SHADOW, Miscopies.KEPT_LIGHT, Miscopies.PLUMB, Miscopies.GREYBACK),
		on("lab_city_crater", Miscopies.LEVELLER, Miscopies.LEVELLER, Miscopies.LEVELLER));

	private Guards() {
	}

	private static Map.Entry<String, String[]> on(String spec, String... kinds) {
		return Map.entry(spec, kinds);
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(PERIOD, Guards::tick));
	}

	/** The kinds posted at a spec, or none. */
	static String[] at(String spec) {
		return POSTED.getOrDefault(spec, new String[0]);
	}

	private static void tick() {
		for (PlacedSite site : Structures.sites()) {
			String[] guards = at(site.spec);
			if (site.guarded || guards.length == 0) {
				continue;
			}
			ServerLevel level = Structures.levelOf(site);
			if (level == null || !someoneNear(level, site)) {
				continue;
			}
			site.guarded = true;
			Structures.save();
			if (!site.opened) {
				post(level, site, guards);
			}
		}
	}

	private static boolean someoneNear(ServerLevel level, PlacedSite site) {
		for (ServerPlayer player : level.players()) {
			double offX = Math.max(0, Math.max(site.x - player.getX(), player.getX() - site.x - site.width));
			double offZ = Math.max(0, Math.max(site.z - player.getZ(), player.getZ() - site.z - site.depth));
			if (player.isAlive() && !player.isSpectator() && Math.hypot(offX, offZ) <= RANGE && player.getY() >= site.minY - RANGE && player.getY() <= site.maxY + RANGE) {
				return true;
			}
		}
		return false;
	}

	/** Spreads the guards over the site, on the level somebody walks in at, or round it where it has no room for them. */
	static void post(ServerLevel level, PlacedSite site, String[] guards) {
		double reach = Math.max(site.width, site.depth) / 2.0 + 3;
		double start = ThreadLocalRandom.current().nextDouble(Math.PI * 2);
		StructureSpec spec = StructureSpec.load(site.spec);
		int floor = site.y + (spec == null ? 0 : spec.ground()) + 1;
		for (int i = 0; i < guards.length; i++) {
			double angle = start + i * Math.PI * 2 / guards.length;
			BlockPos spot = Room.in(level, site.centreX(), site.centreZ(), site.width, site.depth, floor, angle, TALL, BROAD);
			if (spot == null) {
				int x = (int) Math.floor(site.centreX() + Math.cos(angle) * reach);
				int z = (int) Math.floor(site.centreZ() + Math.sin(angle) * reach);
				spot = new BlockPos(x, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
			}
			Miscopies.guard(guards[i], level, Vec3.atBottomCenterOf(spot));
		}
	}
}
