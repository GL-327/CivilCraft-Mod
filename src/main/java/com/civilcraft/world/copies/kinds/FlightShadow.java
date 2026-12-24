package com.civilcraft.world.copies.kinds;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.piece.FlightLand;
import it.unimi.dsi.fastutil.shorts.ShortOpenHashSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.SectionPos;
import net.minecraft.network.protocol.game.ClientboundSectionBlocksUpdatePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;

/**
 * The shadow of the machine in F12 for one person while it is something else: the shadow of a gull that beats its wings three times, or
 * none at all. The sand itself is never changed. That one person is told that it is, and told the truth again afterwards.
 */
final class FlightShadow {
	/** Ticks between two beats, and the ground it covers in the machine's measure. */
	private static final int BEAT = 13;
	private static final int FROM_C = -112, TO_C = 84, FROM_S = -150, TO_S = 344;

	/** What lies where in one picture of it. */
	private interface Shape {
		boolean dark(int c, int s);
	}

	private final ServerPlayer viewer;
	private final ServerLevel level;
	private final FlightLand land;
	private final List<Shape> frames;
	private final int beat;
	/** Which picture each chunk was told last. The others still have the truth. Somebody may walk off in the middle of it. */
	private final Map<Long, Shape> told = new HashMap<>();
	private int age;

	private FlightShadow(ServerPlayer viewer, FlightLand land, List<Shape> frames, int beat) {
		this.viewer = viewer;
		this.level = viewer.level();
		this.land = land;
		this.frames = frames;
		this.beat = beat;
	}

	static FlightShadow bird(ServerPlayer viewer, FlightLand land) {
		Shape up = (c, s) -> gull(c, s, 1), down = (c, s) -> gull(c, s, 0.62);
		return new FlightShadow(viewer, land, List.of(up, down, up, down, up, down, up), BEAT);
	}

	static FlightShadow gone(ServerPlayer viewer, FlightLand land, int ticks) {
		return new FlightShadow(viewer, land, List.of((c, s) -> false), ticks);
	}

	/** One tick. True once the sand is itself again. */
	boolean tick() {
		if (viewer.hasDisconnected() || viewer.level() != level) {
			return true;
		}
		if (age % beat == 0) {
			Shape now = age / beat < frames.size() ? frames.get(age / beat) : null;
			send(now);
			if (now == null) {
				return true;
			}
		}
		age++;
		return false;
	}

	/** Tells the viewer what is different in the next picture. Null is what is really there. */
	private void send(Shape now) {
		BlockState shade = Blk.of("cc:flight_shade"), sand = Blk.of("cc:flight_sand");
		int cx0 = land.x + FROM_S >> 4, cx1 = land.x + TO_S >> 4, cz0 = land.z - TO_C >> 4, cz1 = land.z - FROM_C >> 4, sees = Math.min(15, viewer.requestedViewDistance());
		for (int cx = cx0; cx <= cx1; cx++) {
			for (int cz = cz0; cz <= cz1; cz++) {
				long key = ChunkPos.pack(cx, cz);
				Shape before = told.get(key);
				if (before == null && (now == null || Math.hypot(cx - (viewer.getBlockX() >> 4), cz - (viewer.getBlockZ() >> 4)) > sees)) {
					continue;
				}
				LevelChunk chunk = level.getChunkSource().getChunkNow(cx, cz);
				if (chunk == null) {
					told.remove(key);
					continue;
				}
				int index = level.getSectionIndex(FlightLand.BASE), y = FlightLand.BASE & 15;
				LevelChunkSection real = chunk.getSection(index), shows = null;
				ShortOpenHashSet changed = new ShortOpenHashSet();
				for (int lx = 0; lx < 16; lx++) {
					for (int lz = 0; lz < 16; lz++) {
						BlockState is = real.getBlockState(lx, y, lz);
						if (!is.is(shade.getBlock()) && !is.is(sand.getBlock()) && !is.is(Blk.of("cc:flight_black_sand").getBlock())) {
							continue;
						}
						int c = land.c((cz << 4) + lz), s = land.s((cx << 4) + lx);
						BlockState a = shown(now, is, c, s, shade, sand), b = shown(before, is, c, s, shade, sand);
						if (a != b) {
							shows = shows == null ? real.copy() : shows;
							shows.setBlockState(lx, y, lz, a, false);
							changed.add((short) (lx << 8 | lz << 4 | y));
						}
					}
				}
				if (shows != null) {
					viewer.connection.send(new ClientboundSectionBlocksUpdatePacket(SectionPos.of(cx, FlightLand.BASE >> 4, cz), changed, shows));
				}
				told.put(key, now);
			}
		}
	}

	private static BlockState shown(Shape shape, BlockState is, int c, int s, BlockState shade, BlockState sand) {
		if (shape == null) {
			return is;
		}
		return shape.dark(c, s) ? shade : is.is(shade.getBlock()) ? sand : is;
	}

	/** A gull from above with its head into the wind, as wide as the machine's shadow. {@code open} is how far its wings are out. */
	static boolean gull(int c, int s, double open) {
		double x = c + 14, y = Math.abs(s - 92);
		// The body, the head and the beak.
		if (Math.pow(x / 50, 2) + Math.pow(y / 13, 2) < 1 || Math.pow((x + 54) / 13, 2) + Math.pow(y / 9.5, 2) < 1 || x < -62 && x > -84 && y < (x + 84) * 0.17) {
			return true;
		}
		// The tail, a fan with a notch in it.
		if (x > 36 && x < 78 - Math.abs(Math.cos(y / 4)) * 4 && y < 5 + (x - 36) * 0.52) {
			return true;
		}
		double span = 214 * open, t = y / span;
		if (t > 1) {
			return false;
		}
		// Each wing goes forward to the wrist and back from there to the tip, and ends in five fingers.
		double front = t < 0.42 ? -22 - 34 * Math.sin(t / 0.42 * Math.PI / 2) : -56 + 92 * Math.pow((t - 0.42) / 0.58, 1.7), chord = t < 0.42 ? 48 - 8 * t : 44.6 * Math.pow(1 - (t - 0.42) / 0.58, 0.62);
		if (t > 0.74 && Math.abs(Math.sin(y / 5.5)) < (t - 0.74) * 2.2) {
			return false;
		}
		return x > front && x < front + chord + 2 * Math.sin(y / 3.5);
	}
}
