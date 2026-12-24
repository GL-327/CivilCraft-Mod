package com.civilcraft.items.ability.city;

import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Landing;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * A place on a wall that has room for a door: {@code feet} is the free cell in front of it with floor under it and {@code front} is the way
 * the wall looks. Somebody who comes out stands in that cell.
 */
record DoorSpot(ServerLevel level, BlockPos feet, Direction front) {
	private static final double REACH = 5;
	private static final int DOWN = 3;

	/** Either a place for a door or the reason why there is none, for the player to read. */
	record Search(@Nullable DoorSpot spot, String problem) {
	}

	/** The place for a door on the wall a player points at. */
	static Search pointedAt(ServerPlayer player) {
		ServerLevel level = player.level();
		Vec3 eye = player.getEyePosition();
		BlockHitResult hit = level.clip(new ClipContext(eye, eye.add(player.getLookAngle().scale(REACH)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
		if (hit.getType() == HitResult.Type.MISS || hit.getDirection().getAxis().isVertical()) {
			return none("Point the chalk at a wall in front of you.");
		}
		Direction front = hit.getDirection();
		BlockPos cell = hit.getBlockPos().relative(front);
		for (int down = 0; down <= DOWN; down++) {
			BlockPos feet = cell.below(down);
			if (!level.getBlockState(feet).getCollisionShape(level, feet).isEmpty()) {
				break;
			}
			if (Landing.safe(level, feet)) {
				DoorSpot spot = new DoorSpot(level, feet, front);
				return !spot.wall(0) || !spot.wall(1) ? none("The wall has to be flat and two blocks high.")
					: !spot.within(player) ? none("Step closer to the wall.") : new Search(spot, "");
			}
		}
		return none("There is no floor to stand on in front of that wall.");
	}

	private static Search none(String problem) {
		return new Search(null, problem);
	}

	/** Whether the wall is flat {@code up} blocks over the floor of the door. */
	boolean wall(int up) {
		BlockPos at = feet.above(up).relative(front.getOpposite());
		return level.getBlockState(at).isFaceSturdy(level, at, front);
	}

	/** Whether nothing solid is between the player and the door, not even bars or a fence: chalk does not let anybody out of a cage. */
	private boolean within(ServerPlayer player) {
		Vec3 from = player.position().add(0, 1, 0), to = at(0, 1, 0.5);
		int steps = (int) Math.ceil(from.distanceTo(to) / 0.25);
		for (int i = 0; i <= steps; i++) {
			if (!level.noCollision(AABB.ofSize(from.lerp(to, i / (double) Math.max(1, steps)), 0.5, 0.5, 0.5))) {
				return false;
			}
		}
		return true;
	}

	/** The middle of the door on the wall, at the floor. */
	Vec3 foot() {
		return Vec3.atBottomCenterOf(feet).subtract(front.getUnitVec3().scale(0.5));
	}

	/** A point {@code x} blocks to the right of the middle as somebody sees it who looks at the wall, {@code y} up and {@code out} from the wall. */
	Vec3 at(double x, double y, double out) {
		return foot().add(offset(x, y, out));
	}

	/** The same point as seen from {@link #foot}. */
	Vec3 offset(double x, double y, double out) {
		return front.getCounterClockWise().getUnitVec3().scale(x).add(front.getUnitVec3().scale(out)).add(0, y, 0);
	}

	/** A transform at such a point with +X to the right, +Y up and +Z out of the wall. */
	Xf on(double x, double y, double out) {
		return Xf.at(offset(x, y, out)).rotY(-front.toYRot());
	}

	/** Where somebody stands who has come out. */
	Vec3 exit() {
		return at(0, 0, 0.6);
	}

	/** Whether there is room and floor for the player at {@link #exit}, with the ground loaded first. */
	boolean clearFor(ServerPlayer player) {
		level.getChunk(feet.getX() >> 4, feet.getZ() >> 4);
		return Landing.safe(level, feet) && level.noCollision(player, player.getBoundingBox().move(exit().subtract(player.position())));
	}

	boolean isLoaded() {
		return level.isLoaded(feet);
	}

	/** Whether somebody stands in front of this door and is walking into it. */
	boolean enteredBy(ServerPlayer player) {
		Vec3 from = player.position().subtract(foot());
		Vec3 out = front.getUnitVec3(), right = front.getCounterClockWise().getUnitVec3();
		Vec3 look = Vec3.directionFromRotation(0, player.getYRot());
		return DoorPair.enters(from.dot(out), from.dot(right), from.y, -look.dot(out));
	}
}
