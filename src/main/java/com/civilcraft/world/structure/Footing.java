package com.civilcraft.world.structure;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Sets people, creatures and dropped things back on open ground when a lot of blocks were written round them at once. */
public final class Footing {
	private static final int REACH = 24;

	private Footing() {
	}

	/** Ground went up: everyone from {@code floor} on who is inside a block or shut in under one comes out under the open sky. */
	public static void raised(ServerLevel level, AABB box, int floor) {
		for (LivingEntity who : level.getEntitiesOfClass(LivingEntity.class, box, each -> each.getY() >= floor && moves(each))) {
			if (!open(level, who)) {
				free(level, who);
			}
		}
	}

	/** Ground was put back: whoever and whatever it closed in comes out on top. Somebody in a cave under it stays there. */
	public static void settled(ServerLevel level, AABB box) {
		for (Entity who : level.getEntitiesOfClass(Entity.class, box, each -> each instanceof ItemEntity || each instanceof LivingEntity living && moves(living))) {
			if (!level.noCollision(who)) {
				free(level, who);
			}
		}
	}

	private static boolean moves(LivingEntity who) {
		return who.isAlive() && !who.noPhysics && !(who instanceof ArmorStand) && !(who instanceof ServerPlayer player && player.isSpectator());
	}

	/** Whether it stands clear of every block with nothing solid over its head. */
	static boolean open(ServerLevel level, Entity who) {
		BlockPos at = who.blockPosition();
		return level.noCollision(who) && level.getHeight(Heightmap.Types.MOTION_BLOCKING, at.getX(), at.getZ()) <= who.getY() + 1;
	}

	/** Moves it to the nearest open ground. False when there is none within reach. */
	static boolean free(ServerLevel level, Entity who) {
		Vec3 to = nearest(level, who);
		if (to == null) {
			return false;
		}
		who.teleportTo(to.x, to.y, to.z);
		who.resetFallDistance();
		return true;
	}

	/** The nearest top of the ground it fits on. A block up or down counts like a block to the side, so a roof is the last choice. */
	private static @Nullable Vec3 nearest(ServerLevel level, Entity who) {
		BlockPos from = who.blockPosition();
		BlockPos.MutableBlockPos under = new BlockPos.MutableBlockPos();
		Vec3 best = null;
		double least = Double.MAX_VALUE;
		for (int ring = 0; ring <= REACH && ring < least; ring++) {
			for (int dx = -ring; dx <= ring; dx++) {
				for (int dz = -ring; dz <= ring; dz += Math.abs(dx) == ring || ring == 0 ? 1 : 2 * ring) {
					int x = from.getX() + dx;
					int z = from.getZ() + dz;
					int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
					double cost = Math.hypot(dx, dz) + Math.abs(y - from.getY());
					BlockState ground = level.getBlockState(under.set(x, y - 1, z));
					if (cost >= least || !ground.getFluidState().isEmpty() || ground.is(BlockTags.LEAVES)) {
						continue;
					}
					Vec3 at = new Vec3(x + 0.5, y, z + 0.5);
					if (level.noCollision(who, who.getDimensions(who.getPose()).makeBoundingBox(at))) {
						best = at;
						least = cost;
					}
				}
			}
		}
		return best;
	}
}
