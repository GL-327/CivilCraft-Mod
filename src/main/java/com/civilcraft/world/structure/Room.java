package com.civilcraft.world.structure;

import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.AABB;
import org.jspecify.annotations.Nullable;

/** Finds a place for a creature that belongs to a building: on the level somebody walks in at, with room to walk about, never on the roof. */
public final class Room {
	/** How far above or below that level it may be. */
	private static final int REACH = 6;
	/** How many blocks of floor there must be to walk on from there. */
	private static final int FLOOR = 40;
	private static final int TRIES = 48;

	private Room() {
	}

	/**
	 * A spot in a building this wide and deep round a middle, on the side of it {@code angle} points to. {@code floor} is where the feet of
	 * somebody are who walks in, {@code tall} how many blocks of air the creature needs and {@code body} how broad it is. Null when there is
	 * nowhere.
	 */
	public static @Nullable BlockPos in(ServerLevel level, double middleX, double middleZ, int width, int depth, int floor, double angle, int tall, double body) {
		BlockPos best = null;
		int off = REACH + 1;
		for (int i = 0; i < TRIES && off > 1; i++) {
			double turn = angle + (i % 2 == 0 ? 1 : -1) * (i / 12) * 0.25;
			double out = 0.3 + (i / 2 % 6 - 2) * 0.05;
			int x = (int) Math.floor(middleX + Math.cos(turn) * width * out);
			int z = (int) Math.floor(middleZ + Math.sin(turn) * depth * out);
			level.getChunk(x >> 4, z >> 4);
			for (int step = 0; step < off * 2 - 1; step++) {
				BlockPos pos = new BlockPos(x, floor + (step % 2 == 0 ? step / 2 : -(step + 1) / 2), z);
				if (fits(level, pos, tall) && free(level, pos, tall, body) && wide(level, pos, tall)) {
					best = pos;
					off = (step + 1) / 2;
				}
			}
		}
		return best;
	}

	/** Whether something this tall can stand there: on something firm, out of the water and with air over it. */
	public static boolean fits(ServerLevel level, BlockPos pos, int tall) {
		for (int up = 1; up < tall; up++) {
			if (!level.getBlockState(pos.above(up)).isAir()) {
				return false;
			}
		}
		return level.getBlockState(pos).getCollisionShape(level, pos).isEmpty() && level.getFluidState(pos).isEmpty()
			&& level.getBlockState(pos.below()).isFaceSturdy(level, pos.below(), Direction.UP);
	}

	/** Whether a body this broad stands there without an arm in a wall. */
	private static boolean free(ServerLevel level, BlockPos pos, int tall, double body) {
		double half = body / 2, x = pos.getX() + 0.5, z = pos.getZ() + 0.5;
		return level.noCollision(new AABB(x - half, pos.getY() + 0.05, z - half, x + half, pos.getY() + tall - 0.05, z + half));
	}

	/** Whether it could walk about from there: not in a cupboard, in a hollow wall or on a ledge. */
	private static boolean wide(ServerLevel level, BlockPos from, int tall) {
		Set<BlockPos> seen = new HashSet<>(Set.of(from));
		ArrayDeque<BlockPos> next = new ArrayDeque<>(seen);
		while (!next.isEmpty() && seen.size() < FLOOR) {
			BlockPos at = next.removeFirst();
			for (Direction way : Direction.Plane.HORIZONTAL) {
				for (int up = 1; up >= -1; up--) {
					BlockPos to = at.relative(way).above(up);
					if (!seen.contains(to) && fits(level, to, tall)) {
						seen.add(to);
						next.add(to);
						break;
					}
				}
			}
		}
		return seen.size() >= FLOOR;
	}
}
