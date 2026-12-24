package com.civilcraft.items.ability.finds;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LightBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Pocket of Light: leaves lights that nobody can see. Whoever holds it sees where they are and can take them back. */
final class LightPouch {
	private static final int SEES = 8;
	private static final int PERIOD = 10;
	private static final double TAKES = 6;
	private static final int GOLD = 0xFFE27A;

	private LightPouch() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(PERIOD, () -> server.getPlayerList().getPlayers().forEach(LightPouch::show)));
	}

	static boolean use(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		BlockHitResult hit = Finds.aimed(player);
		if (hit == null) {
			return City.refuse(player, "Point at a block to leave a light on it.");
		}
		BlockPos cell = hit.getBlockPos().relative(hit.getDirection());
		BlockState there = level.getBlockState(cell);
		if (there.is(Blocks.LIGHT)) {
			return take(player, cell);
		}
		boolean water = there.is(Blocks.WATER) && there.getFluidState().isSource();
		if (!there.isAir() && !water) {
			return City.refuse(player, "There is no room for a light there.");
		}
		if (!Protection.allow(player, Action.PLACE, cell)) {
			return false;
		}
		level.setBlock(cell, Blocks.LIGHT.defaultBlockState().setValue(LightBlock.LEVEL, LightBlock.MAX_LEVEL).setValue(LightBlock.WATERLOGGED, water), Block.UPDATE_ALL);
		Fx.burst(level, Vec3.atCenterOf(cell), 0.5, GOLD, 5, 12, "mote");
		Sfx.play(level, Vec3.atCenterOf(cell), SoundEvents.AMETHYST_BLOCK_CHIME, 1f, 1.4f);
		return true;
	}

	/** Sneaking takes back the light nearest to where somebody looks. */
	static boolean takeBack(AbilityUse use) {
		BlockPos cell = nearest(use.player());
		return cell == null ? City.refuse(use.player(), "There is no light there to take back.") : take(use.player(), cell);
	}

	private static boolean take(ServerPlayer player, BlockPos cell) {
		if (!Protection.allow(player, Action.BREAK, cell)) {
			return false;
		}
		ServerLevel level = player.level();
		boolean water = level.getFluidState(cell).is(Fluids.WATER);
		level.setBlock(cell, water ? Blocks.WATER.defaultBlockState() : Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
		Sfx.play(level, Vec3.atCenterOf(cell), SoundEvents.AMETHYST_BLOCK_CHIME, 1f, 0.8f);
		return true;
	}

	static @Nullable BlockPos nearest(ServerPlayer player) {
		Vec3 eye = player.getEyePosition(), look = player.getLookAngle();
		BlockPos best = null;
		double least = 1.2;
		for (BlockPos pos : BlockPos.withinBoxByManhattanDistance(player.blockPosition(), SEES, SEES, SEES)) {
			if (!player.level().getBlockState(pos).is(Blocks.LIGHT)) {
				continue;
			}
			Vec3 to = Vec3.atCenterOf(pos).subtract(eye);
			double ahead = to.dot(look);
			if (ahead < 0 || ahead > TAKES) {
				continue;
			}
			double off = to.subtract(look.scale(ahead)).length();
			if (off < least) {
				least = off;
				best = pos.immutable();
			}
		}
		return best;
	}

	/** A spark in every light near whoever has it in the hand. Only they see it. */
	private static void show(ServerPlayer player) {
		if (!Finds.LIGHT.equals(CustomItems.idOf(player.getMainHandItem()))) {
			return;
		}
		ServerLevel level = player.level();
		ParticleOptions spark = Viewers.dust(GOLD, 1.5f);
		BlockPos at = player.blockPosition();
		for (BlockPos pos : BlockPos.betweenClosed(at.offset(-SEES, -SEES, -SEES), at.offset(SEES, SEES, SEES))) {
			if (level.getBlockState(pos).is(Blocks.LIGHT)) {
				level.sendParticles(player, spark, true, true, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, 2, 0.08, 0.08, 0.08, 0);
			}
		}
	}
}
