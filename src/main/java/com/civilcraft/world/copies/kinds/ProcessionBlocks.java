package com.civilcraft.world.copies.kinds;

import com.civilcraft.world.copies.piece.ElephantBlocks;
import it.unimi.dsi.fastutil.longs.Long2ObjectMap;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongIterator;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import it.unimi.dsi.fastutil.shorts.ShortOpenHashSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.IntStream;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.network.protocol.game.ClientboundSectionBlocksUpdatePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.phys.Vec3;

/**
 * The column of E12 for one person whose game shows no displays: the elephants near them in blocks. The blocks are only told to that person and
 * never stand in the world, so nothing has to be put back and nobody else pays for them. A near one goes on a block at a time and one further
 * off three at once, a different one every tick, and only what is not the same as before is sent.
 */
final class ProcessionBlocks {
	private static final double NEAR = 64, FAR = 150;
	private static final int MOST = 7;
	private static final BlockState AIR = net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();

	private static final class Laid {
		Long2ObjectOpenHashMap<BlockState> blocks = new Long2ObjectOpenHashMap<>();
		double s = -1e9, turn;
	}

	final ServerPlayer viewer;
	private final Procession column;
	private final Map<Integer, Laid> laid = new HashMap<>();
	private int next;

	ProcessionBlocks(ServerPlayer viewer, Procession column) {
		this.viewer = viewer;
		this.column = column;
	}

	void close() {
		if (!viewer.hasDisconnected() && viewer.level() == column.level) {
			laid.values().forEach(each -> send(column.level, viewer, each.blocks, new Long2ObjectOpenHashMap<>()));
		}
		laid.clear();
	}

	void tick(long now) {
		Vec3 at = viewer.position();
		// Whoever stands on something only they are told about is not flying.
		if (now % 20 == 0) {
			viewer.connection.resetFlyingTicks();
		}
		if (now % 20 == 0) {
			List<Integer> near = IntStream.range(0, Procession.COUNT).boxed().filter(i -> column.now(i).whole() > 0.02 && column.now(i).at().distanceTo(at) < FAR).sorted(java.util.Comparator.comparingDouble(i -> column.now(i).at().distanceTo(at)))
				.limit(MOST).toList();
			for (Integer gone : Set.copyOf(laid.keySet())) {
				if (!near.contains(gone)) {
					send(column.level, viewer, laid.remove(gone).blocks, new Long2ObjectOpenHashMap<>());
				}
			}
			near.forEach(i -> laid.computeIfAbsent(i, key -> new Laid()));
		}
		if (laid.isEmpty()) {
			return;
		}
		List<Integer> order = laid.keySet().stream().sorted().toList();
		int i = order.get(Math.floorMod(next++, order.size()));
		Laid each = laid.get(i);
		Procession.Place p = column.now(i);
		double edge = Math.max(column.edge(0), 1 - p.whole()), turn = edge <= 0 ? 0 : edge * Math.IEEEremainder(Math.atan2(at.z - p.at().z, at.x - p.at().x) - p.heading(), Math.PI);
		double step = p.at().distanceTo(at) < NEAR ? 1 : 3;
		if (Math.abs(p.s() - each.s) < step && Math.abs(turn - each.turn) < 0.1) {
			return;
		}
		each.s = p.s();
		each.turn = turn;
		Long2ObjectOpenHashMap<BlockState> blocks = ElephantBlocks.get().lay(new Vec3(Math.floor(p.at().x) + 0.5, Math.floor(p.at().y + 0.4), Math.floor(p.at().z) + 0.5), p.heading() + turn, p.slope(), p.steps(), (i * 5 + i / 6) % 6, 1,
			column.level.getMaxY() + 1);
		// Nothing of him covers the mountain.
		blocks.keySet().removeIf(key -> !free(column.level, key));
		send(column.level, viewer, each.blocks, blocks);
		each.blocks = blocks;
	}

	/** Whether a place has nothing in it but air or a skin of snow, as far as anybody knows without loading land. */
	static boolean free(ServerLevel level, long key) {
		int x = BlockPos.getX(key), y = BlockPos.getY(key), z = BlockPos.getZ(key);
		LevelChunk chunk = level.getChunkSource().getChunkNow(x >> 4, z >> 4);
		return chunk != null && chunk.getBlockState(new BlockPos(x, y, z)).canBeReplaced();
	}

	/** Tells somebody that some blocks are there now and others are not any more, a section at a time. */
	static void send(ServerLevel level, ServerPlayer to, Long2ObjectOpenHashMap<BlockState> before, Long2ObjectOpenHashMap<BlockState> now) {
		Map<Long, LongOpenHashSet> sections = new HashMap<>();
		for (Long2ObjectMap.Entry<BlockState> each : now.long2ObjectEntrySet()) {
			if (before.get(each.getLongKey()) != each.getValue()) {
				sections.computeIfAbsent(SectionPos.blockToSection(each.getLongKey()), key -> new LongOpenHashSet()).add(each.getLongKey());
			}
		}
		for (LongIterator it = before.keySet().iterator(); it.hasNext(); ) {
			long key = it.nextLong();
			if (!now.containsKey(key)) {
				sections.computeIfAbsent(SectionPos.blockToSection(key), k -> new LongOpenHashSet()).add(key);
			}
		}
		sections.forEach((section, keys) -> {
			SectionPos at = SectionPos.of(section);
			LevelChunkSection told = new LevelChunkSection(level.palettedContainerFactory());
			LevelChunk chunk = level.getChunkSource().getChunkNow(at.x(), at.z());
			ShortOpenHashSet changed = new ShortOpenHashSet(keys.size());
			for (LongIterator it = keys.iterator(); it.hasNext(); ) {
				long key = it.nextLong();
				BlockPos pos = BlockPos.of(key);
				BlockState state = now.get(key);
				if (state == null) {
					state = chunk == null ? AIR : chunk.getBlockState(pos);
				}
				told.setBlockState(pos.getX() & 15, pos.getY() & 15, pos.getZ() & 15, state, false);
				changed.add(SectionPos.sectionRelativePos(pos));
			}
			to.connection.send(new ClientboundSectionBlocksUpdatePacket(at, changed, told));
		});
	}
}
