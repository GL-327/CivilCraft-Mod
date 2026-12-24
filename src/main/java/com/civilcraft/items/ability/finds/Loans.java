package com.civilcraft.items.ability.finds;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import com.civilcraft.world.protect.Protection.Verdict;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Blocks that stand for a while and are then what they were before. Nobody can break one, nothing blows it up or pushes it, and every one
 * is written down until it is back, so what a crash leaves standing is cleared when the server is next up.
 */
final class Loans {
	private static final class Row {
		String world;
		int x;
		int y;
		int z;
		String was;
		String is;
	}

	private static final class Saved {
		List<Row> rows = new ArrayList<>();
	}

	private record Spot(ResourceKey<Level> world, BlockPos pos) {
	}

	private record Loan(BlockState was, BlockState is) {
	}

	private static final JsonStore<Saved> STORE = JsonStore.open("loaned_blocks.json", Saved.class, Saved::new);
	private static final Map<Spot, Loan> OUT = new HashMap<>();

	private Loans() {
	}

	static void init() {
		Protection.addRule(Protection.FIRST + 1, query -> {
			if (OUT.isEmpty() || query.action() == Action.PVP || query.action() == Action.SPAWN || !OUT.containsKey(new Spot(query.level().dimension(), query.pos()))) {
				return Verdict.PASS;
			}
			return query.player() == null ? Verdict.DENY : Verdict.deny("&7That is only there for a moment.");
		});
		ServerLifecycleEvents.SERVER_STARTED.register(Loans::clearUp);
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> OUT.clear());
	}

	static boolean isOut(ServerLevel level, BlockPos pos) {
		return OUT.containsKey(new Spot(level.dimension(), pos));
	}

	/** Puts a block there for now. False when one already stands there on loan. Call {@link #write} once a batch is up. */
	static boolean put(ServerLevel level, BlockPos pos, BlockState state) {
		Spot spot = new Spot(level.dimension(), pos.immutable());
		if (OUT.containsKey(spot)) {
			return false;
		}
		BlockState was = level.getBlockState(pos);
		OUT.put(spot, new Loan(was, state));
		level.setBlock(pos, state, Block.UPDATE_ALL);
		return true;
	}

	/** It is again what it was, unless something else has come to stand there meanwhile. */
	static void back(ServerLevel level, BlockPos pos) {
		Loan loan = OUT.remove(new Spot(level.dimension(), pos));
		if (loan != null && level.getBlockState(pos).is(loan.is.getBlock())) {
			level.setBlock(pos, loan.was, Block.UPDATE_ALL);
		}
	}

	/** Writes down what is out right now. */
	static void write() {
		List<Row> rows = new ArrayList<>();
		OUT.forEach((spot, loan) -> {
			Row row = new Row();
			row.world = spot.world.identifier().toString();
			row.x = spot.pos.getX();
			row.y = spot.pos.getY();
			row.z = spot.pos.getZ();
			row.was = BlockStateParser.serialize(loan.was);
			row.is = BlockStateParser.serialize(loan.is);
			rows.add(row);
		});
		STORE.get().rows = rows;
		STORE.markDirty();
		STORE.save();
	}

	private static void clearUp(MinecraftServer server) {
		List<Row> left = STORE.get().rows;
		if (left == null || left.isEmpty()) {
			return;
		}
		for (Row row : left) {
			ServerLevel level = server.getLevel(ResourceKey.create(Registries.DIMENSION, Identifier.parse(row.world)));
			if (level == null) {
				continue;
			}
			BlockPos pos = new BlockPos(row.x, row.y, row.z);
			try {
				if (level.getBlockState(pos).is(state(level, row.is).getBlock())) {
					level.setBlock(pos, state(level, row.was), Block.UPDATE_ALL);
				}
			} catch (CommandSyntaxException e) {
				CivilCraft.LOGGER.warn("A loaned block at {} could not be put back: {}", pos, e.getMessage());
			}
		}
		CivilCraft.LOGGER.info("Put back {} blocks that a stop had left standing", left.size());
		OUT.clear();
		write();
	}

	private static BlockState state(ServerLevel level, String text) throws CommandSyntaxException {
		return BlockStateParser.parseForBlock(level.holderLookup(Registries.BLOCK), text, false).blockState();
	}
}
