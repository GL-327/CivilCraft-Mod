package com.civilcraft.vfx;

import com.civilcraft.bedrock.Platform;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

/** Who sees which version of an effect: pack sprites for Java, vanilla particles for Bedrock. */
public final class Viewers {
	static final double RANGE = 64;
	private static final Set<UUID> PREVIEW = new HashSet<>();

	private Viewers() {
	}

	/** True on Bedrock, or for a player who asked to see the Bedrock versions with {@code /cca vfx bedrock}. */
	public static boolean bedrock(ServerPlayer player) {
		return PREVIEW.contains(player.getUUID()) || Platform.isBedrock(player);
	}

	/** Flips the preview for one player and returns whether it is now on. */
	static boolean togglePreview(ServerPlayer player) {
		if (!PREVIEW.remove(player.getUUID())) {
			PREVIEW.add(player.getUUID());
			return true;
		}
		return false;
	}

	static void forget(ServerPlayer player) {
		PREVIEW.remove(player.getUUID());
	}

	static void reset() {
		PREVIEW.clear();
	}

	/** The Bedrock players within range of {@code at}; empty, and cheap, on a server with none. */
	public static List<ServerPlayer> bedrockNear(ServerLevel level, Vec3 at) {
		List<ServerPlayer> out = null;
		for (ServerPlayer p : level.players()) {
			if (p.position().distanceToSqr(at) <= RANGE * RANGE && bedrock(p)) {
				if (out == null) {
					out = new ArrayList<>(2);
				}
				out.add(p);
			}
		}
		return out == null ? List.of() : out;
	}

	/** Sends a particle to the Bedrock players only. */
	public static void particle(ServerLevel level, Vec3 at, ParticleOptions type, int count, double dx, double dy, double dz, double speed) {
		for (ServerPlayer p : bedrockNear(level, at)) {
			level.sendParticles(p, type, false, false, at.x, at.y, at.z, count, dx, dy, dz, speed);
		}
	}

	/** Particles in a ring of {@code radius} round {@code centre}, flat. */
	public static void ring(ServerLevel level, Vec3 centre, double radius, ParticleOptions type, int points) {
		List<ServerPlayer> who = bedrockNear(level, centre);
		if (who.isEmpty()) {
			return;
		}
		for (int i = 0; i < points; i++) {
			double a = Math.PI * 2 * i / points;
			Vec3 p = centre.add(Math.cos(a) * radius, 0, Math.sin(a) * radius);
			for (ServerPlayer viewer : who) {
				level.sendParticles(viewer, type, false, false, p.x, p.y, p.z, 1, 0, 0, 0, 0);
			}
		}
	}

	/** Particles spread over a sphere of {@code radius}. */
	public static void sphere(ServerLevel level, Vec3 centre, double radius, ParticleOptions type, int points) {
		List<ServerPlayer> who = bedrockNear(level, centre);
		if (who.isEmpty()) {
			return;
		}
		for (int i = 0; i < points; i++) {
			Vec3 d = FxMath.fan(i, points, false).scale(radius);
			for (ServerPlayer viewer : who) {
				level.sendParticles(viewer, type, false, false, centre.x + d.x, centre.y + d.y, centre.z + d.z, 1, 0, 0, 0, 0);
			}
		}
	}

	/** Particles along a straight line, {@code spacing} blocks apart, at most 60. */
	public static void line(ServerLevel level, Vec3 from, Vec3 to, ParticleOptions type, double spacing) {
		List<ServerPlayer> who = bedrockNear(level, from.add(to).scale(0.5));
		if (who.isEmpty()) {
			return;
		}
		Vec3 d = to.subtract(from);
		int n = (int) Math.max(2, Math.min(60, d.length() / Math.max(0.1, spacing)));
		for (int i = 0; i <= n; i++) {
			Vec3 p = from.add(d.scale((double) i / n));
			for (ServerPlayer viewer : who) {
				level.sendParticles(viewer, type, false, false, p.x, p.y, p.z, 1, 0, 0, 0, 0);
			}
		}
	}

	/** A coloured dust particle, the closest vanilla thing to a tinted sprite. */
	public static ParticleOptions dust(int rgb, float size) {
		return new DustParticleOptions(rgb & 0xFFFFFF, size);
	}
}
