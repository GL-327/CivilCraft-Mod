package com.civilcraft.world.copies;

import com.civilcraft.CivilCraft;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * What a doorway stands in. Where people step out of one there is the whole works, a structure of its own (structures/gate_*.json, drawn by
 * {@code tools/gate.py}): two presses with their jaws on the frame, coolant, coils and a desk on either side. A way down in the
 * middle of somebody's hall has a frame that two people could carry, put up out of what they had.
 *
 * @param foot the middle of the sill, at floor height
 * @param front the way people step out
 * @param desks where the desks are, counted from the foot
 * @param grips where the works hold the frame and sparks jump from, counted from the foot
 */
record Threshold(Vec3 foot, Direction front, double width, double height, List<Vec3> desks, List<Vec3> grips, double label) {
	/** The sill of a works' doorway in its structure. */
	private static final int MIDDLE = 14, FILM = 8;
	/** One look for each line, and the great copies' lines share the last two. */
	private static final String[] LOOKS = {"gate_home", "gate_street", "gate_water", "gate_paper", "gate_bearings", "gate_growth", "gate_works", "gate_weather",
		"gate_mending", "gate_signal", "gate_stone", "gate_stone"};

	/** The structure that holds the doorway people come into a copy by. */
	static String works(Copy copy) {
		return copy.line >= 1 && copy.line <= LOOKS.length ? LOOKS[copy.line - 1] : "gate_plain";
	}

	/** The low corner of the works whose sill is at {@code sill}, the first free block over the floor. */
	static BlockPos corner(BlockPos sill) {
		return sill.offset(-MIDDLE, -1, -FILM);
	}

	/** The doorway people come into a copy by, whose sill is at {@code sill}. */
	static Threshold works(BlockPos sill) {
		return new Threshold(Vec3.atBottomCenterOf(sill), Direction.NORTH, 5, 6, List.of(new Vec3(5.5, 0, -4), new Vec3(-5.5, 0, 4)),
			List.of(new Vec3(-4.6, 1.5, -1.6), new Vec3(4.6, 1.5, -1.6), new Vec3(-4.6, 5.5, 1.6), new Vec3(4.6, 5.5, 1.6), new Vec3(-2, 7.8, -1.4), new Vec3(2, 7.8, 1.4)), 14.6);
	}

	/** Builds the works in a world that was made before there were any. Nothing happens while some of the ground is not loaded. */
	static void raise(ServerLevel level, CopySites.Placed works, BlockState fill, boolean floats, long seed) {
		if (level.getBlockState(works.at(MIDDLE - 3, 3, FILM)).is(Blocks.CRYING_OBSIDIAN)) {
			return;
		}
		int x1 = works.x() + works.width() - 1, z1 = works.z() + works.depth() - 1;
		for (int cx = works.x() >> 4; cx <= x1 >> 4; cx++) {
			for (int cz = works.z() >> 4; cz <= z1 >> 4; cz++) {
				if (level.getChunkSource().getChunkNow(cx, cz) == null) {
					return;
				}
			}
		}
		for (int cx = works.x() >> 4; cx <= x1 >> 4; cx++) {
			for (int cz = works.z() >> 4; cz <= z1 >> 4; cz++) {
				CopySites.build(level, new ChunkPos(cx, cz), works, fill, floats, seed);
			}
		}
		CivilCraft.LOGGER.info("Built the works of the doorway at {} {} {}", works.middleX(), works.y(), works.middleZ());
	}

	/**
	 * The small frame for a doorway in somebody's hall. It goes up in whatever air there is and leaves the hall's own blocks alone, and the
	 * light goes out of it while it is broken.
	 */
	static Threshold frame(ServerLevel level, BlockPos sill, @Nullable BlockPos towards, boolean alive) {
		Direction front = facing(level, sill, towards);
		Direction right = front.getClockWise();
		BlockState inner = (alive ? Blocks.CRYING_OBSIDIAN : Blocks.OBSIDIAN).defaultBlockState(), steel = Blocks.POLISHED_DEEPSLATE.defaultBlockState();
		for (int side = -1; side <= 1; side += 2) {
			for (int y = 0; y <= 4; y++) {
				put(level, sill.relative(right, side * 2).above(y), inner);
			}
			Direction in = side > 0 ? right.getOpposite() : right;
			for (int y = 0; y < 4; y++) {
				put(level, sill.relative(right, side * 3).above(y), y == 1 ? Blocks.COPPER_BLOCK.waxed().exposed().defaultBlockState()
					: y == 3 ? Blocks.POLISHED_DEEPSLATE_STAIRS.defaultBlockState().setValue(StairBlock.FACING, in) : steel);
			}
			put(level, sill.relative(right, side * 2).above(5), Blocks.LANTERN.defaultBlockState().setValue(LanternBlock.HANGING, false));
		}
		for (int a = -1; a <= 1; a++) {
			put(level, sill.relative(right, a).above(4), inner);
			put(level, sill.relative(right, a).above(5), Blocks.POLISHED_DEEPSLATE_SLAB.defaultBlockState());
		}
		BlockPos desk = sill.relative(right, 3).relative(front, 2);
		if (!level.getBlockState(desk.below()).isAir()) {
			put(level, desk, Blocks.POLISHED_DEEPSLATE_STAIRS.defaultBlockState().setValue(StairBlock.FACING, front.getOpposite()).setValue(StairBlock.HALF, Half.TOP));
		}
		Vec3 r = right.getUnitVec3();
		return new Threshold(Vec3.atBottomCenterOf(sill), front, 3, 4, List.of(r.scale(3).add(front.getUnitVec3().scale(2))),
			List.of(r.scale(-3).add(0, 1.5, 0), r.scale(3).add(0, 1.5, 0), r.scale(2).add(0, 5.2, 0)), 5.9);
	}

	/** Towards the middle of the hall, or along whichever way has fewer walls in it. */
	private static Direction facing(ServerLevel level, BlockPos sill, @Nullable BlockPos towards) {
		Direction best = Direction.NORTH;
		double least = Double.MAX_VALUE;
		for (Direction each : Direction.Plane.HORIZONTAL) {
			double score = 0;
			for (int a = -3; a <= 3; a++) {
				for (int y = 0; y < 5; y++) {
					BlockPos at = sill.relative(each.getClockWise(), a).above(y);
					score += ours(level.getBlockState(at)) ? -0.5 : level.getBlockState(at).isAir() ? 0 : 1;
					score += Math.abs(a) < 2 && !level.getBlockState(at.relative(each)).isAir() ? 0.5 : 0;
				}
			}
			if (towards != null) {
				Vec3 way = Vec3.atLowerCornerOf(towards.subtract(sill)).multiply(1, 0, 1).normalize();
				score -= way.dot(each.getUnitVec3()) * 2.5;
			}
			if (score < least) {
				least = score;
				best = each;
			}
		}
		return best;
	}

	private static boolean ours(BlockState state) {
		return state.is(Blocks.CRYING_OBSIDIAN) || state.is(Blocks.OBSIDIAN);
	}

	private static void put(ServerLevel level, BlockPos at, BlockState state) {
		BlockState now = level.getBlockState(at);
		if (now != state && (now.isAir() || now.canBeReplaced() || ours(now) && ours(state))) {
			level.setBlock(at, state, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
		}
	}

	/** How far in front of the light somebody is, behind it when negative. */
	double before(Vec3 at) {
		return at.subtract(foot).dot(front.getUnitVec3());
	}

	/** Whether a body at this spot would fit through the opening. */
	boolean within(Vec3 at) {
		return Math.abs(at.subtract(foot).dot(front.getClockWise().getUnitVec3())) < width / 2 + 0.1 && at.y - foot.y > -0.8 && at.y - foot.y < height - 0.6;
	}
}
