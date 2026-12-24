package com.civilcraft.items.ability.campus;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.items.ability.finds.Finds;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.AbstractBedBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.piston.MovingPistonBlock;
import net.minecraft.world.level.block.piston.PistonHeadBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.ChestType;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Left Handed Screwdriver: turns a block that already stands, a quarter at a time or over onto its head. */
final class Screwdriver {
	private Screwdriver() {
	}

	static boolean quarter(AbilityUse use) {
		return work(use.player(), false);
	}

	static boolean over(AbilityUse use) {
		return work(use.player(), true);
	}

	private static boolean work(ServerPlayer player, boolean over) {
		BlockHitResult hit = Finds.aimed(player);
		if (hit == null) {
			return City.refuse(player, "Point at the block you want to turn.");
		}
		ServerLevel level = player.level();
		BlockPos pos = hit.getBlockPos();
		BlockState state = level.getBlockState(pos);
		BlockState turned = loose(level, pos, state) ? over ? tipped(state) : turned(state) : null;
		if (turned == null || turned == state) {
			return City.refuse(player, over ? "That has no other way up." : "That has no screws in it.");
		}
		if (!turned.canSurvive(level, pos)) {
			return City.refuse(player, "It would fall off.");
		}
		if (!Protection.allow(player, Action.BREAK, pos) || !Protection.allow(player, Action.PLACE, pos)) {
			return false;
		}
		level.setBlock(pos, Block.updateFromNeighbourShapes(turned, level, pos), Block.UPDATE_ALL);
		level.neighborChanged(pos, turned.getBlock(), null);
		Vec3 at = Vec3.atCenterOf(pos);
		Sfx.play(level, at, SoundEvents.ITEM_FRAME_ROTATE_ITEM, 1f, over ? 0.8f : 1.2f);
		Sfx.play(level, at, City.sound("block.copper.hit"), 0.7f, over ? 1.1f : 1.5f);
		Vec3 front = at.add(Vec3.atLowerCornerOf(hit.getDirection().getUnitVec3i()).scale(0.55));
		level.sendParticles(ParticleTypes.ELECTRIC_SPARK, front.x, front.y, front.z, 5, 0.12, 0.12, 0.12, 0.3);
		return true;
	}

	/** Whether it is a block of its own that nothing else hangs on: no half of a door or a bed, no piston that is out and nothing that cannot be broken. */
	private static boolean loose(ServerLevel level, BlockPos pos, BlockState state) {
		if (state.isAir() || state.getDestroySpeed(level, pos) < 0) {
			return false;
		}
		Block block = state.getBlock();
		boolean ours = !"minecraft".equals(BuiltInRegistries.BLOCK.getKey(block).getNamespace());
		if (ours && !(block instanceof RotatedPillarBlock) || block instanceof AbstractBedBlock || block instanceof DoorBlock || block instanceof PistonHeadBlock || block instanceof MovingPistonBlock) {
			return false;
		}
		return !state.getValueOrElse(BlockStateProperties.EXTENDED, false) && state.getValueOrElse(BlockStateProperties.CHEST_TYPE, ChestType.SINGLE) == ChestType.SINGLE
			&& !state.hasProperty(BlockStateProperties.DOUBLE_BLOCK_HALF);
	}

	/** A quarter turn to the right, seen from above. Something that lies or looks up stands up first. */
	static @Nullable BlockState turned(BlockState state) {
		if (state.hasProperty(BlockStateProperties.ROTATION_16)) {
			return state.setValue(BlockStateProperties.ROTATION_16, (state.getValue(BlockStateProperties.ROTATION_16) + 1) % 16);
		}
		if (state.hasProperty(BlockStateProperties.AXIS)) {
			return state.setValue(BlockStateProperties.AXIS, state.getValue(BlockStateProperties.AXIS) == Direction.Axis.X ? Direction.Axis.Z : Direction.Axis.X);
		}
		if (state.hasProperty(BlockStateProperties.FACING) && state.getValue(BlockStateProperties.FACING).getAxis() == Direction.Axis.Y) {
			return state.setValue(BlockStateProperties.FACING, Direction.NORTH);
		}
		for (Property<?> way : new Property<?>[] {BlockStateProperties.FACING, BlockStateProperties.HORIZONTAL_FACING, BlockStateProperties.FACING_HOPPER, BlockStateProperties.ORIENTATION}) {
			if (state.hasProperty(way)) {
				return state.rotate(Rotation.CLOCKWISE_90);
			}
		}
		return null;
	}

	/** The other way up: stairs and slabs over onto their heads, logs onto their ends and things with a front looking up, then down, then ahead again. */
	static @Nullable BlockState tipped(BlockState state) {
		if (state.hasProperty(BlockStateProperties.HALF)) {
			return state.setValue(BlockStateProperties.HALF, state.getValue(BlockStateProperties.HALF) == Half.TOP ? Half.BOTTOM : Half.TOP);
		}
		if (state.hasProperty(BlockStateProperties.SLAB_TYPE)) {
			SlabType type = state.getValue(BlockStateProperties.SLAB_TYPE);
			return type == SlabType.DOUBLE ? null : state.setValue(BlockStateProperties.SLAB_TYPE, type == SlabType.TOP ? SlabType.BOTTOM : SlabType.TOP);
		}
		if (state.hasProperty(BlockStateProperties.AXIS)) {
			return state.setValue(BlockStateProperties.AXIS, state.getValue(BlockStateProperties.AXIS) == Direction.Axis.Y ? Direction.Axis.X : Direction.Axis.Y);
		}
		if (state.hasProperty(BlockStateProperties.FACING)) {
			return state.setValue(BlockStateProperties.FACING, switch (state.getValue(BlockStateProperties.FACING)) {
				case UP -> Direction.DOWN;
				case DOWN -> Direction.NORTH;
				default -> Direction.UP;
			});
		}
		return null;
	}
}
