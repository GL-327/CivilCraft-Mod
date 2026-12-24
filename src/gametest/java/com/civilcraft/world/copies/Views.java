package com.civilcraft.world.copies;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;

/** Finds spots in the open to photograph a structure from. */
public final class Views {
	private static final int TURNS = 24;

	private Views() {
	}

	/** Where to stand and which way to look, as x, y, z, yaw and pitch: over the roofs, or as somebody walking up to it sees it. */
	public static double[] of(ServerLevel level, CopySites.Placed placed, boolean high) {
		int floor = placed.y() + placed.sink(), tall = placed.spec().sizeY() - placed.sink();
		double wide = Math.max(placed.width(), placed.depth()), far = Math.min(high ? wide * 0.62 + 12 : wide * 0.5 + 12, 72);
		Vec3 target = new Vec3(placed.middleX() + 0.5, floor + (high ? Math.min(tall * 0.35, 14) : Math.min(tall * 0.4, 10)), placed.middleZ() + 0.5);
		AABB box = new AABB(placed.x(), placed.y(), placed.z(), placed.x() + placed.width(), placed.y() + placed.spec().sizeY(), placed.z() + placed.depth()).inflate(1);
		Vec3 best = target.add(far, far, far);
		double bestScore = -1;
		for (int i = 0; i < TURNS; i++) {
			double angle = Math.PI * 0.75 + i * Math.PI * 2 / TURNS;
			int x = Mth.floor(target.x + Math.cos(angle) * far), z = Mth.floor(target.z + Math.sin(angle) * far);
			for (int up = 0; up < 3; up++) {
				int y = high ? floor + (int) (Math.min(tall * 0.55, 26) + far * 0.3) + up * 8 : ground(level, x, floor, z) + 3 + up * 4;
				BlockPos spot = new BlockPos(x, y, z);
				if (!level.getBlockState(spot).isAir() || !level.getBlockState(spot.above()).isAir()) {
					continue;
				}
				Vec3 from = Vec3.atCenterOf(spot);
				double clear = 0;
				for (int side = -1; side <= 1; side++) {
					Vec3 to = target.add(-Math.sin(angle) * side * wide * 0.3, 0, Math.cos(angle) * side * wide * 0.3);
					BlockHitResult hit = level.clip(new ClipContext(from, to, ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, CollisionContext.empty()));
					clear += hit.getType() == HitResult.Type.MISS || box.contains(hit.getLocation()) ? 1 : 0.6 * hit.getLocation().distanceTo(from) / to.distanceTo(from);
				}
				boolean open = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) <= y;
				double score = clear + (open ? 0.5 : 0) - up * 0.1 - i * 0.002;
				if (score > bestScore) {
					bestScore = score;
					best = from;
				}
			}
		}
		Vec3 look = target.subtract(best);
		return new double[] {best.x, best.y - 1.6, best.z, Math.toDegrees(Math.atan2(-look.x, look.z)), -Math.toDegrees(Math.atan2(look.y, Math.hypot(look.x, look.z)))};
	}

	/** The first open height over the ground near a floor, whatever hangs over it. */
	private static int ground(ServerLevel level, int x, int floor, int z) {
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos(x, floor + 24, z);
		int top = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
		if (top <= floor + 24) {
			return Math.max(top, floor - 12);
		}
		for (int y = floor + 24; y > floor - 24; y--) {
			if (level.getBlockState(at.setY(y)).isAir() && !level.getBlockState(at.setY(y - 1)).isAir()) {
				return y;
			}
		}
		return floor + 6;
	}
}
