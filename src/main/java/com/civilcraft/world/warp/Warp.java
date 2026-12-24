package com.civilcraft.world.warp;

import com.civilcraft.core.config.Config;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.Gates;
import com.civilcraft.world.rift.Rift;
import com.civilcraft.world.rift.Rifts;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.ai.village.poi.PoiManager;
import net.minecraft.world.entity.ai.village.poi.PoiTypes;
import net.minecraft.world.phys.Vec3;

/**
 * How far reality has come apart at a spot, from 0 to 100. Open tunnels, rifts and portals each give off warp that falls away
 * with distance, and the spot reads the strongest of them: sources never add. Inside a copy it is a constant set by how deep the
 * copy is. New sources are one line in {@link #SOURCES}.
 */
public final class Warp {
	/** Something that gives off warp: the warp it gives at a position in a world, 0 when it does not reach. */
	@FunctionalInterface
	public interface Source {
		double at(ServerLevel level, Vec3 pos);
	}

	public static final double MAX = 100;
	/** At and above this warp the three highest mob tiers can appear. */
	public static final double BEYOND = 75;

	public static final double TUNNEL_PEAK = 100;
	public static final double TUNNEL_REACH = 160;
	public static final double RIFT_PEAK = 55;
	public static final double RIFT_REACH = 96;
	public static final double NETHER_PORTAL_PEAK = 15;
	public static final double NETHER_PORTAL_REACH = 32;
	public static final double END_PORTAL_PEAK = 25;
	public static final double END_PORTAL_REACH = 48;
	/** A copy's warp runs from this at the first copy to {@link #MAX} at the last. */
	public static final double COPY_SHALLOWEST = 40;

	/** Every kind of source in the main world. Adding one is adding a line here. */
	private static final List<Source> SOURCES = new ArrayList<>(List.of(
		(level, pos) -> nearest(Gates.openWildTunnels(), pos, TUNNEL_PEAK, TUNNEL_REACH),
		Warp::riftWarp,
		Warp::netherPortalWarp,
		(level, pos) -> nearest(Portals.endPortals(level), pos, END_PORTAL_PEAK, END_PORTAL_REACH)));

	private Warp() {
	}

	public static void register(Source source) {
		SOURCES.add(source);
	}

	/** The warp at a position: the copy's constant inside a copy, otherwise the strongest source in reach. */
	public static double at(ServerLevel level, Vec3 pos) {
		Copy copy = Copies.of(level);
		if (copy != null) {
			return copyWarp(copy.depth());
		}
		double strongest = 0;
		for (Source source : SOURCES) {
			strongest = Math.max(strongest, source.at(level, pos));
		}
		return Math.clamp(strongest, 0, MAX);
	}

	/** The warp that counts for a mob spawning here: nothing while warp tiers are switched off. */
	public static double forMobs(ServerLevel level, Vec3 pos) {
		return Config.get().warpTiers ? at(level, pos) : 0;
	}

	/** The warp as a whole percent, as shown to a player. */
	public static int percent(ServerLevel level, Vec3 pos) {
		return (int) Math.round(at(level, pos));
	}

	/** A copy's warp from its depth (0 at the first copy, 1 at the last). The only place a copy's number turns into warp. */
	public static double copyWarp(double depth) {
		return COPY_SHALLOWEST + (MAX - COPY_SHALLOWEST) * Math.clamp(depth, 0, 1);
	}

	/** A source of this peak that reaches this far: full at its centre, nothing at {@code reach}, a straight line between. */
	public static double falloff(double peak, double reach, double distance) {
		return distance >= reach ? 0 : peak * (1 - Math.max(0, distance) / reach);
	}

	/** Sources do not add: what one spot reads is the strongest of them. */
	public static double strongest(double... readings) {
		double top = 0;
		for (double reading : readings) {
			top = Math.max(top, reading);
		}
		return Math.min(MAX, top);
	}

	private static double nearest(List<BlockPos> places, Vec3 pos, double peak, double reach) {
		double best = 0;
		for (BlockPos place : places) {
			best = Math.max(best, falloff(peak, reach, Math.hypot(pos.x - place.getX() - 0.5, pos.z - place.getZ() - 0.5)));
		}
		return best;
	}

	private static double riftWarp(ServerLevel level, Vec3 pos) {
		double best = 0;
		for (Rift rift : Rifts.active()) {
			if (!rift.done() && rift.level == level) {
				best = Math.max(best, falloff(RIFT_PEAK, RIFT_REACH, Math.hypot(pos.x - rift.centre.x, pos.z - rift.centre.z)));
			}
		}
		return best;
	}

	private static double netherPortalWarp(ServerLevel level, Vec3 pos) {
		BlockPos at = BlockPos.containing(pos);
		double best = 0;
		for (var record : level.getPoiManager().getInRange(type -> type.is(PoiTypes.NETHER_PORTAL), at, (int) NETHER_PORTAL_REACH, PoiManager.Occupancy.ANY).toList()) {
			best = Math.max(best, falloff(NETHER_PORTAL_PEAK, NETHER_PORTAL_REACH, Math.hypot(pos.x - record.getPos().getX() - 0.5, pos.z - record.getPos().getZ() - 0.5)));
		}
		return best;
	}
}
