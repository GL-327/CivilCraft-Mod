package com.civilcraft.world.labs;

import com.civilcraft.vfx.Glow;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Vfx;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.stream.IntStream;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CopperBulbBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Where each part goes and what it puts into the world. Ring, pipe, cable and generator are real blocks. The leaves are drawn. */
final class Fitting {
	static final BlockState PLATE = Blocks.CUT_COPPER.waxed().weathered().defaultBlockState();
	static final BlockState PLATE_DARK = Blocks.CUT_COPPER.waxed().oxidized().defaultBlockState();
	private static final BlockState STEP = Blocks.CUT_COPPER_STAIRS.waxed().oxidized().defaultBlockState();
	static final BlockState PIPE = Blocks.COPPER_GRATE.waxed().oxidized().defaultBlockState();
	static final BlockState CABLE = Blocks.CONCRETE.black().defaultBlockState();
	static final BlockState PAD = Blocks.CUT_COPPER.waxed().oxidized().defaultBlockState();
	static final BlockState CASE = Blocks.COPPER_GRATE.waxed().weathered().defaultBlockState();
	static final BlockState CORE = Blocks.REDSTONE_BLOCK.defaultBlockState();
	static final BlockState ROD = Blocks.LIGHTNING_ROD.waxed().unaffected().defaultBlockState();
	static final BlockState BULB = Blocks.COPPER_BULB.waxed().unaffected().defaultBlockState().setValue(CopperBulbBlock.LIT, true);
	private static final int GOLD = 0xFFC23A;
	private static final int FROST = 0x9FE8FF;

	private Fitting() {
	}

	/** Where the next of this part goes for somebody standing at {@code from}: the nearest gap for ring and leaves, the next length for pipe and cable. */
	static @Nullable BlockPos target(Door door, Parts.Step step, Vec3 from) {
		return switch (step) {
			case RING -> {
				Integer n = nearestSegment(door, from);
				yield n == null ? null : BlockPos.containing(door.segmentMiddle(n));
			}
			case LEAVES -> {
				Integer n = nearestLeaf(door, from);
				yield n == null ? null : door.leafCells(n).get(1);
			}
			case COOLANT -> door.coolant < door.coolantCells().size() ? door.coolantCells().get(door.coolant) : null;
			case CABLE -> door.cable < door.cableCells().size() ? door.cableCells().get(door.cable) : null;
			case POWER -> bedMiddle(door);
			case START -> null;
		};
	}

	static void fit(ServerLevel level, Door door, Parts.Step step, Vec3 from) {
		switch (step) {
			case RING -> {
				Integer n = nearestSegment(door, from);
				if (n == null) {
					return;
				}
				List<BlockPos> cells = door.segmentCells(n);
				for (int i = 0; i < cells.size(); i++) {
					level.setBlock(cells.get(i), i % 2 == 0 ? PLATE : PLATE_DARK, Block.UPDATE_ALL);
				}
				door.segments.add(n);
				Vec3 middle = door.segmentMiddle(n);
				Sfx.play(level, middle, SoundEvents.ANVIL.placeSound().orElseThrow().value(), 0.8f, 0.6f);
				Vfx.puff(level, middle, 2.2, 0x8A8F96);
				Glow.pulse(level, middle, 0.8, GOLD, 24);
			}
			case LEAVES -> {
				Integer n = nearestLeaf(door, from);
				if (n == null) {
					return;
				}
				door.leaves.add(n);
				Vec3 middle = Vec3.atCenterOf(door.leafCells(n).get(1));
				Sfx.play(level, middle, SoundEvents.IRON_TRAPDOOR_CLOSE, 1f, 0.7f);
				Vfx.nova(level, middle, 1.0, FROST);
			}
			case COOLANT -> {
				List<BlockPos> cells = door.coolantCells();
				int end = Math.min(cells.size(), door.coolant + Parts.COOLANT_PER);
				for (int i = door.coolant; i < end; i++) {
					level.setBlock(cells.get(i), PIPE, Block.UPDATE_ALL);
					Sfx.burst(level, Vec3.atCenterOf(cells.get(i)).add(0, 0.6, 0), ParticleTypes.SNOWFLAKE, 6, 0.02);
				}
				door.coolant = end;
				Sfx.play(level, Vec3.atCenterOf(cells.get(end - 1)), SoundEvents.COPPER.placeSound().orElseThrow().value(), 1f, 0.8f);
			}
			case CABLE -> {
				List<BlockPos> cells = door.cableCells();
				int end = Math.min(cells.size(), door.cable + Parts.CABLE_PER);
				for (int i = door.cable; i < end; i++) {
					level.setBlock(cells.get(i), CABLE, Block.UPDATE_ALL);
					Sfx.burst(level, Vec3.atCenterOf(cells.get(i)).add(0, 0.6, 0), ParticleTypes.ELECTRIC_SPARK, 5, 0.05);
				}
				door.cable = end;
				Sfx.play(level, Vec3.atCenterOf(cells.get(end - 1)), SoundEvents.WOOL.placeSound().orElseThrow().value(), 1f, 0.6f);
			}
			case POWER -> {
				if (door.fromNothing) {
					door.bedCells().forEach(cell -> level.setBlock(cell, PAD, Block.UPDATE_ALL));
				}
				List<BlockPos> cells = generatorCells(door);
				for (int i = 0; i < cells.size(); i++) {
					level.setBlock(cells.get(i), i == cells.size() - 1 ? ROD : i == cells.size() - 2 ? CORE : CASE, Block.UPDATE_ALL);
				}
				level.setBlock(door.powerPoint(), BULB, Block.UPDATE_CLIENTS);
				door.powered = true;
				Vec3 middle = Vec3.atCenterOf(bedMiddle(door).above());
				Sfx.play(level, middle, SoundEvents.ANVIL_LAND, 0.7f, 0.5f);
				Sfx.play(level, middle, SoundEvents.BEACON_POWER_SELECT, 1f, 0.6f);
				Vfx.flash(level, middle.add(0, 1, 0), 2.4, GOLD);
			}
			case START -> {
			}
		}
	}

	/** A step on both sides wherever the rim stands a whole block over the floor, so people walk through and need no jump. */
	static void steps(ServerLevel level, Door door) {
		List<BlockPos> ring = new ArrayList<>();
		for (int n = 1; n <= DoorMarkers.SEGMENTS; n++) {
			ring.addAll(door.segmentCells(n));
		}
		int sill = ring.stream().mapToInt(BlockPos::getY).min().orElseThrow();
		Vec3 axis = door.axis();
		Direction along = Direction.getApproximateNearest(axis.x, axis.y, axis.z);
		for (BlockPos cell : ring) {
			for (Direction out : new Direction[] {along, along.getOpposite()}) {
				BlockPos step = cell.relative(out);
				if (cell.getY() == sill && !ring.contains(step) && level.getBlockState(step).canBeReplaced() && level.getFluidState(step).isEmpty()
					&& level.getBlockState(step.below()).isFaceSturdy(level, step.below(), Direction.UP)) {
					level.setBlock(step, STEP.setValue(StairBlock.FACING, out.getOpposite()), Block.UPDATE_ALL);
				}
			}
		}
	}

	/** The generator: a casing over the bed and a core under a rod in the middle. The core and the rod come last. */
	static List<BlockPos> generatorCells(Door door) {
		BlockPos middle = bedMiddle(door);
		List<BlockPos> cells = new ArrayList<>();
		for (BlockPos bed : door.bedCells()) {
			if (!bed.equals(middle)) {
				cells.add(bed.above());
			}
		}
		cells.add(middle.above());
		cells.add(middle.above(2));
		return cells;
	}

	static BlockPos bedMiddle(Door door) {
		List<BlockPos> bed = door.bedCells();
		return bed.get(bed.size() / 2);
	}

	private static @Nullable Integer nearestSegment(Door door, Vec3 from) {
		return door.markers().toFit(door.fromNothing).stream().filter(n -> !door.segments.contains(n))
			.min(Comparator.comparingDouble(n -> door.segmentMiddle(n).distanceTo(from))).orElse(null);
	}

	private static @Nullable Integer nearestLeaf(Door door, Vec3 from) {
		return IntStream.rangeClosed(1, DoorMarkers.LEAVES).boxed().filter(n -> !door.leaves.contains(n))
			.min(Comparator.comparingDouble(n -> Vec3.atCenterOf(door.leafCells(n).get(1)).distanceTo(from))).orElse(null);
	}
}
