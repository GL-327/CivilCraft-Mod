package com.civilcraft.items.ability.campus;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.level.block.AbstractBedBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.piston.MovingPistonBlock;
import net.minecraft.world.level.block.piston.PistonHeadBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import org.jspecify.annotations.Nullable;

/**
 * What is on a sheet of carbon paper: blocks, each by where it stands from the corner that was clicked first, and which way whoever copied
 * them looked. Only what they are is kept, never what is in them.
 */
record Pattern(Map<BlockPos, BlockState> blocks, Direction front) {
	static final int LONGEST = 12;
	private static final String PALETTE = "copy_palette";
	private static final String CELLS = "copy_cells";
	private static final String FRONT = "copy_front";

	/** Copies what stands between two corners. */
	static Pattern of(ServerLevel level, BlockPos first, BlockPos second, Direction front) {
		Map<BlockPos, BlockState> blocks = new LinkedHashMap<>();
		for (BlockPos pos : BlockPos.betweenClosed(first, second)) {
			BlockState state = level.getBlockState(pos);
			if (copies(state)) {
				blocks.put(pos.subtract(first), dry(state));
			}
		}
		return new Pattern(blocks, front);
	}

	/** Whether the paper takes it: it has to be something that can be carried and set down as one piece. */
	private static boolean copies(BlockState state) {
		Block block = state.getBlock();
		return !state.isAir() && block.asItem() instanceof BlockItem && !(block instanceof AbstractBedBlock) && !(block instanceof PistonHeadBlock) && !(block instanceof MovingPistonBlock)
			&& !state.getValueOrElse(BlockStateProperties.EXTENDED, false);
	}

	private static BlockState dry(BlockState state) {
		return state.trySetValue(BlockStateProperties.WATERLOGGED, false).trySetValue(BlockStateProperties.POWERED, false).trySetValue(BlockStateProperties.LIT, false)
			.trySetValue(BlockStateProperties.OPEN, false);
	}

	/** Where everything goes when the first corner is here and whoever builds it looks this way, from the ground up. */
	Map<BlockPos, BlockState> at(BlockPos corner, Direction looks) {
		Rotation turn = turn(front, looks);
		List<Map.Entry<BlockPos, BlockState>> sorted = new ArrayList<>(blocks.entrySet());
		sorted.sort(Map.Entry.comparingByKey((a, b) -> Integer.compare(a.getY(), b.getY())));
		Map<BlockPos, BlockState> out = new LinkedHashMap<>();
		for (Map.Entry<BlockPos, BlockState> each : sorted) {
			out.put(corner.offset(each.getKey().rotate(turn)), each.getValue().rotate(turn));
		}
		return out;
	}

	static Rotation turn(Direction from, Direction to) {
		return switch (Math.floorMod(to.get2DDataValue() - from.get2DDataValue(), 4)) {
			case 1 -> Rotation.CLOCKWISE_90;
			case 2 -> Rotation.CLOCKWISE_180;
			case 3 -> Rotation.COUNTERCLOCKWISE_90;
			default -> Rotation.NONE;
		};
	}

	static boolean on(CompoundTag extra) {
		return extra.contains(CELLS);
	}

	void write(CompoundTag extra) {
		List<BlockState> palette = new ArrayList<>();
		int[] cells = new int[blocks.size()];
		int i = 0;
		for (Map.Entry<BlockPos, BlockState> each : blocks.entrySet()) {
			int index = palette.indexOf(each.getValue());
			if (index < 0) {
				index = palette.size();
				palette.add(each.getValue());
			}
			BlockPos at = each.getKey();
			// Each side is at most a dozen long either way, so a place takes three times five bits.
			cells[i++] = index << 15 | at.getX() + 15 << 10 | at.getY() + 15 << 5 | at.getZ() + 15;
		}
		ListTag names = new ListTag();
		palette.forEach(state -> names.add(StringTag.valueOf(BlockStateParser.serialize(state))));
		extra.put(PALETTE, names);
		extra.putIntArray(CELLS, cells);
		extra.putInt(FRONT, front.get2DDataValue());
	}

	static void wipe(CompoundTag extra) {
		extra.remove(PALETTE);
		extra.remove(CELLS);
		extra.remove(FRONT);
	}

	/** Reads a sheet. A block this version of the game does not know is left out. */
	static @Nullable Pattern read(ServerLevel level, CompoundTag extra) {
		if (!on(extra)) {
			return null;
		}
		List<BlockState> palette = new ArrayList<>();
		for (var name : extra.getListOrEmpty(PALETTE)) {
			palette.add(state(level, name.asString().orElse("")));
		}
		Map<BlockPos, BlockState> blocks = new LinkedHashMap<>();
		for (int cell : extra.getIntArray(CELLS).orElse(new int[0])) {
			BlockState state = cell >> 15 < palette.size() ? palette.get(cell >> 15) : null;
			if (state != null) {
				blocks.put(new BlockPos((cell >> 10 & 31) - 15, (cell >> 5 & 31) - 15, (cell & 31) - 15), state);
			}
		}
		return new Pattern(blocks, Direction.from2DDataValue(extra.getIntOr(FRONT, 0)));
	}

	private static @Nullable BlockState state(ServerLevel level, String text) {
		try {
			return BlockStateParser.parseForBlock(level.holderLookup(Registries.BLOCK), text, false).blockState();
		} catch (CommandSyntaxException e) {
			return null;
		}
	}

	/** Whether a block already stands as the paper has it. How it joins its neighbours and whether it is open or lit does not count. */
	static boolean stands(BlockState there, BlockState wanted) {
		if (!there.is(wanted.getBlock())) {
			return false;
		}
		return same(there, wanted, BlockStateProperties.FACING) && same(there, wanted, BlockStateProperties.HORIZONTAL_FACING) && same(there, wanted, BlockStateProperties.AXIS)
			&& same(there, wanted, BlockStateProperties.HALF) && same(there, wanted, BlockStateProperties.SLAB_TYPE);
	}

	private static <T extends Comparable<T>> boolean same(BlockState a, BlockState b, net.minecraft.world.level.block.state.properties.Property<T> what) {
		return !a.hasProperty(what) || !b.hasProperty(what) || a.getValue(what).equals(b.getValue(what));
	}
}
